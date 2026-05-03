from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Sum
from django.utils import timezone

from clinical.models import Prescription, PrescriptionItem
from core.models import HospitalAwareModel
from staff.models import StaffProfile


def _next_code(model_class, prefix):
    with transaction.atomic():
        last = model_class.objects.select_for_update().order_by("-id").first()
        next_id = (last.id + 1) if last else 1
        return f"{prefix}-{next_id:05d}"


class DrugCategory(HospitalAwareModel):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["hospital", "name"], name="unique_drug_category_name")]
        indexes = [models.Index(fields=["hospital", "name"])]

    def __str__(self):
        return self.name


class Drug(HospitalAwareModel):
    class Unit(models.TextChoices):
        TABLET = "tablet", "Tablet"
        CAPSULE = "capsule", "Capsule"
        VIAL = "vial", "Vial"
        BOTTLE = "bottle", "Bottle"
        AMPULE = "ampule", "Ampule"
        OTHER = "other", "Other"

    drug_code = models.CharField(max_length=20, unique=True, editable=False)
    name = models.CharField(max_length=200)
    generic_name = models.CharField(max_length=200, blank=True, default="")
    category = models.ForeignKey(DrugCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="drugs")
    barcode = models.CharField(max_length=100, blank=True, default="")
    unit = models.CharField(max_length=20, choices=Unit.choices, default=Unit.TABLET)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reorder_level = models.IntegerField(default=10)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["hospital", "name"]), models.Index(fields=["hospital", "drug_code"])]

    @property
    def current_stock(self):
        return self.batches.filter(status=DrugBatch.Status.ACTIVE).aggregate(total=Sum("quantity_remaining"))["total"] or 0

    def clean(self):
        if self.reorder_level < 0:
            raise ValidationError({"reorder_level": "Reorder level cannot be negative."})

    def save(self, *args, **kwargs):
        if not self.drug_code:
            self.drug_code = _next_code(Drug, "DRG")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.drug_code} - {self.name}"


class DrugBatch(HospitalAwareModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        EXPIRED = "expired", "Expired"
        EXHAUSTED = "exhausted", "Exhausted"

    drug = models.ForeignKey(Drug, on_delete=models.CASCADE, related_name="batches")
    batch_number = models.CharField(max_length=100)
    expiry_date = models.DateField(null=True, blank=True)
    quantity_received = models.IntegerField(default=0)
    quantity_remaining = models.IntegerField(default=0)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        ordering = ["expiry_date", "id"]
        indexes = [models.Index(fields=["hospital", "drug", "expiry_date"]), models.Index(fields=["hospital", "status"])]
        constraints = [models.UniqueConstraint(fields=["hospital", "drug", "batch_number"], name="uniq_hospital_drug_batch")]

    def clean(self):
        if self.quantity_received < 0 or self.quantity_remaining < 0:
            raise ValidationError("Batch quantities cannot be negative.")

    def save(self, *args, **kwargs):
        if self.expiry_date and self.expiry_date < date.today() and self.quantity_remaining > 0:
            self.status = self.Status.EXPIRED
        elif self.quantity_remaining <= 0:
            self.status = self.Status.EXHAUSTED
        else:
            self.status = self.Status.ACTIVE
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.drug.name} - {self.batch_number}"


class StockMovement(HospitalAwareModel):
    class MovementType(models.TextChoices):
        PURCHASE = "purchase", "Purchase"
        DISPENSE = "dispense", "Dispense"
        ADJUSTMENT = "adjustment", "Adjustment"
        EXPIRY = "expiry", "Expiry"
        REVERSAL = "reversal", "Reversal"

    drug = models.ForeignKey(Drug, on_delete=models.CASCADE, related_name="movements")
    batch = models.ForeignKey(DrugBatch, on_delete=models.SET_NULL, null=True, blank=True, related_name="movements")
    dispensing = models.ForeignKey("Dispensing", on_delete=models.SET_NULL, null=True, blank=True, related_name="movements")
    dispensing_item = models.ForeignKey("DispensingItem", on_delete=models.SET_NULL, null=True, blank=True, related_name="movements")
    movement_type = models.CharField(max_length=20, choices=MovementType.choices)
    quantity = models.IntegerField()
    reference = models.CharField(max_length=100, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    is_reversed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["hospital", "drug", "movement_type"]), models.Index(fields=["hospital", "reference"])]

    def __str__(self):
        return f"{self.movement_type} {self.quantity} {self.drug.name}"


class DrugSupplier(HospitalAwareModel):
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=200, blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    address = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["hospital", "name"])]

    def __str__(self):
        return self.name


class PharmacyStock(HospitalAwareModel):
    drug = models.OneToOneField(Drug, on_delete=models.CASCADE, related_name="stock")
    quantity = models.IntegerField(default=0)
    batch_number = models.CharField(max_length=100, blank=True, default="")
    expiry_date = models.DateField(null=True, blank=True)
    last_restocked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["hospital", "quantity"])]

    @property
    def is_low_stock(self):
        return self.quantity <= self.drug.reorder_level

    def sync_from_batches(self):
        self.quantity = self.drug.current_stock
        active_batch = self.drug.batches.filter(status=DrugBatch.Status.ACTIVE).order_by("expiry_date").first()
        self.batch_number = active_batch.batch_number if active_batch else ""
        self.expiry_date = active_batch.expiry_date if active_batch else None

    def __str__(self):
        return f"{self.drug.name}: {self.quantity}"


class DrugPurchase(HospitalAwareModel):
    purchase_number = models.CharField(max_length=20, unique=True, editable=False)
    supplier = models.ForeignKey("DrugSupplier", on_delete=models.SET_NULL, null=True, blank=True, related_name="purchases")
    drug = models.ForeignKey(Drug, on_delete=models.CASCADE, related_name="purchases")
    batch_number = models.CharField(max_length=100, blank=True, default="")
    expiry_date = models.DateField(null=True, blank=True)
    quantity = models.IntegerField(default=1)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    received_date = models.DateField()
    notes = models.TextField(blank=True, default="")
    is_received = models.BooleanField(default=False)

    class Meta:
        ordering = ["-received_date"]
        indexes = [models.Index(fields=["hospital", "purchase_number"]), models.Index(fields=["hospital", "received_date"])]

    def clean(self):
        if self.quantity <= 0:
            raise ValidationError({"quantity": "Quantity must be greater than zero."})
        if self.expiry_date and self.expiry_date < self.received_date:
            raise ValidationError({"expiry_date": "Expiry date cannot be before received date."})

    def save(self, *args, **kwargs):
        if not self.purchase_number:
            self.purchase_number = _next_code(DrugPurchase, "PUR")
        self.total_cost = (self.unit_cost or 0) * self.quantity
        super().save(*args, **kwargs)

    @transaction.atomic
    def receive(self, actor=None):
        if self.is_received:
            return
        if not self.expiry_date:
            raise ValidationError({"expiry_date": "Expiry date is required before receiving stock."})
        batch, created = DrugBatch.objects.get_or_create(
            hospital=self.hospital,
            drug=self.drug,
            batch_number=self.batch_number or f"BATCH-{self.purchase_number}",
            defaults={
                "expiry_date": self.expiry_date,
                "quantity_received": self.quantity,
                "quantity_remaining": self.quantity,
                "purchase_price": self.unit_cost,
                "created_by": actor,
            },
        )
        if not created:
            batch.quantity_received += self.quantity
            batch.quantity_remaining += self.quantity
            batch.expiry_date = self.expiry_date
            batch.purchase_price = self.unit_cost
            batch.save()
        StockMovement.objects.create(
            hospital=self.hospital,
            created_by=actor,
            drug=self.drug,
            batch=batch,
            movement_type=StockMovement.MovementType.PURCHASE,
            quantity=self.quantity,
            reference=self.purchase_number,
            notes=self.notes,
        )
        stock, _ = PharmacyStock.objects.get_or_create(hospital=self.hospital, drug=self.drug, defaults={"created_by": actor})
        stock.last_restocked_at = timezone.now()
        stock.sync_from_batches()
        stock.save()
        self.is_received = True
        self.save(update_fields=["is_received", "updated_at"])

    def __str__(self):
        return self.purchase_number


class Dispensing(HospitalAwareModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PARTIAL = "partial", "Partially Dispensed"
        DISPENSED = "dispensed", "Dispensed"
        CANCELLED = "cancelled", "Cancelled"

    dispense_number = models.CharField(max_length=20, unique=True, editable=False)
    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name="dispensing_headers")
    dispensed_by = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="dispensing_headers")
    dispensed_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True, default="")
    is_cancelled = models.BooleanField(default=False)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-dispensed_at"]
        indexes = [models.Index(fields=["hospital", "dispense_number"]), models.Index(fields=["hospital", "status"])]

    def save(self, *args, **kwargs):
        if not self.dispense_number:
            self.dispense_number = _next_code(Dispensing, "DSP")
        super().save(*args, **kwargs)

    def recalculate_total(self):
        total = self.items.aggregate(total=Sum("line_total"))["total"] or Decimal("0.00")
        self.total_amount = total
        self.save(update_fields=["total_amount", "updated_at"])

    @transaction.atomic
    def complete(self, actor=None):
        if self.status == self.Status.DISPENSED:
            return
        if self.status == self.Status.CANCELLED:
            raise ValidationError("Cancelled dispensing cannot be completed.")
        today = date.today()
        any_partial = False
        any_dispensed = False

        for item in self.items.select_for_update().all():
            requested = item.quantity_requested
            to_dispense = item.quantity_dispensed
            if to_dispense < 0:
                raise ValidationError({"quantity_dispensed": "Dispensed quantity cannot be negative."})
            if to_dispense > requested:
                raise ValidationError({"quantity_dispensed": "Dispensed quantity cannot exceed requested quantity."})
            if to_dispense == 0:
                any_partial = True
                continue

            remaining = to_dispense
            if item.batch:
                # Explicit batch path
                batch = DrugBatch.objects.select_for_update().get(id=item.batch_id, hospital=self.hospital, drug=item.drug)
                if batch.expiry_date < today:
                    raise ValidationError("Cannot dispense expired batch.")
                if batch.quantity_remaining < remaining:
                    raise ValidationError("Insufficient stock in selected batch.")
                batch.quantity_remaining -= remaining
                batch.save()
                StockMovement.objects.create(
                    hospital=self.hospital,
                    created_by=actor,
                    drug=item.drug,
                    batch=batch,
                    dispensing=self,
                    dispensing_item=item,
                    movement_type=StockMovement.MovementType.DISPENSE,
                    quantity=-remaining,
                    reference=self.dispense_number,
                    notes=self.notes,
                )
                remaining = 0
            else:
                # FEFO allocation across batches
                batches = (
                    item.drug.batches.select_for_update()
                    .filter(
                        hospital=self.hospital,
                        quantity_remaining__gt=0,
                        expiry_date__isnull=False,
                        expiry_date__gte=today,
                        status=DrugBatch.Status.ACTIVE,
                    )
                    .order_by("expiry_date")
                )
                total_available = sum(b.quantity_remaining for b in batches)
                if total_available < remaining:
                    raise ValidationError(f"Insufficient stock for {item.drug.name}.")
                for batch in batches:
                    if batch.expiry_date < today:
                        raise ValidationError("Cannot dispense expired batch.")
                    if remaining == 0:
                        break
                    take = min(batch.quantity_remaining, remaining)
                    batch.quantity_remaining -= take
                    batch.save()
                    StockMovement.objects.create(
                        hospital=self.hospital,
                        created_by=actor,
                        drug=item.drug,
                        batch=batch,
                        dispensing=self,
                        dispensing_item=item,
                        movement_type=StockMovement.MovementType.DISPENSE,
                        quantity=-take,
                        reference=self.dispense_number,
                        notes=self.notes,
                    )
                    remaining -= take

            item.line_total = (item.unit_price or 0) * to_dispense
            item.save(update_fields=["line_total", "updated_at"])
            any_dispensed = True
            if to_dispense < requested:
                any_partial = True

        for drug in Drug.objects.filter(dispensing_items__dispensing=self).distinct():
            stock, _ = PharmacyStock.objects.get_or_create(hospital=self.hospital, drug=drug, defaults={"created_by": actor})
            stock.sync_from_batches()
            stock.save()

        self.recalculate_total()
        if any_dispensed and any_partial:
            self.status = self.Status.PARTIAL
        elif any_dispensed:
            self.status = self.Status.DISPENSED
        else:
            self.status = self.Status.DRAFT
        self.save(update_fields=["status", "updated_at"])

        total_items = self.prescription.items.count() or 1
        fully_dispensed_items = (
            DispensingItem.objects.filter(dispensing__prescription=self.prescription, dispensing__hospital=self.hospital)
            .values("prescription_item")
            .distinct()
            .count()
        )
        if self.status == self.Status.DISPENSED and fully_dispensed_items >= total_items:
            self.prescription.status = Prescription.Status.DISPENSED
        else:
            self.prescription.status = Prescription.Status.PARTIALLY_DISPENSED
        self.prescription.save(update_fields=["status", "updated_at"])

    @transaction.atomic
    def cancel(self, actor=None):
        if self.status == self.Status.CANCELLED:
            return
        moves = StockMovement.objects.select_for_update().filter(
            hospital=self.hospital,
            dispensing=self,
            movement_type=StockMovement.MovementType.DISPENSE,
            is_reversed=False,
        )
        for move in moves:
            if not move.batch:
                continue
            batch = move.batch
            batch.quantity_remaining += abs(move.quantity)
            batch.save()
            StockMovement.objects.create(
                hospital=self.hospital,
                created_by=actor,
                drug=move.drug,
                batch=batch,
                dispensing=self,
                dispensing_item=move.dispensing_item,
                movement_type=StockMovement.MovementType.REVERSAL,
                quantity=abs(move.quantity),
                reference=self.dispense_number,
                notes="Cancel reversal",
            )
            move.is_reversed = True
            move.save(update_fields=["is_reversed", "updated_at"])

        for drug in Drug.objects.filter(dispensing_items__dispensing=self).distinct():
            stock, _ = PharmacyStock.objects.get_or_create(hospital=self.hospital, drug=drug, defaults={"created_by": actor})
            stock.sync_from_batches()
            stock.save()

        self.status = self.Status.CANCELLED
        self.is_cancelled = True
        self.cancelled_at = timezone.now()
        self.save(update_fields=["status", "is_cancelled", "cancelled_at", "updated_at"])

        # downgrade prescription when cancelled
        remaining_dispensed = Dispensing.objects.filter(
            hospital=self.hospital,
            prescription=self.prescription,
            status__in=[Dispensing.Status.PARTIAL, Dispensing.Status.DISPENSED],
            is_cancelled=False,
        ).exclude(id=self.id).exists()
        self.prescription.status = Prescription.Status.PARTIALLY_DISPENSED if remaining_dispensed else Prescription.Status.ISSUED
        self.prescription.save(update_fields=["status", "updated_at"])

    def __str__(self):
        return self.dispense_number


class DispensingItem(HospitalAwareModel):
    dispensing = models.ForeignKey(Dispensing, on_delete=models.CASCADE, related_name="items")
    drug = models.ForeignKey(Drug, on_delete=models.CASCADE, related_name="dispensing_items")
    batch = models.ForeignKey(DrugBatch, on_delete=models.SET_NULL, null=True, blank=True, related_name="dispensing_items")
    prescription_item = models.ForeignKey(PrescriptionItem, on_delete=models.SET_NULL, null=True, blank=True, related_name="dispensing_items")
    quantity_requested = models.IntegerField(default=1)
    quantity_dispensed = models.IntegerField(default=0)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    line_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["id"]
        indexes = [models.Index(fields=["hospital", "dispensing"]), models.Index(fields=["hospital", "drug"])]

    def clean(self):
        if self.quantity_requested <= 0:
            raise ValidationError({"quantity_requested": "Requested quantity must be greater than zero."})
        if self.quantity_dispensed < 0:
            raise ValidationError({"quantity_dispensed": "Dispensed quantity cannot be negative."})
        if self.quantity_dispensed > self.quantity_requested:
            raise ValidationError({"quantity_dispensed": "Dispensed quantity cannot exceed requested quantity."})

    def save(self, *args, **kwargs):
        # No stock mutation here by design
        self.line_total = (self.unit_price or 0) * self.quantity_dispensed
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.drug.name} x {self.quantity_dispensed}/{self.quantity_requested}"
