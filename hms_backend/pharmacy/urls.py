from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    DispensingViewSet,
    DispensingItemViewSet,
    DrugCategoryViewSet,
    DrugPurchaseViewSet,
    DrugSupplierViewSet,
    DrugViewSet,
    PharmacyStockViewSet,
    StockMovementViewSet,
)

router = DefaultRouter()
router.register("drug-categories", DrugCategoryViewSet, basename="drug-categories")
router.register("drugs", DrugViewSet, basename="drugs")
router.register("stock", PharmacyStockViewSet, basename="stock")
router.register("suppliers", DrugSupplierViewSet, basename="suppliers")
router.register("purchases", DrugPurchaseViewSet, basename="purchases")
router.register("dispensing", DispensingViewSet, basename="dispensing")
router.register("dispensing-items", DispensingItemViewSet, basename="dispensing-items")
router.register("stock-movements", StockMovementViewSet, basename="stock-movements")

urlpatterns = [path("", include(router.urls))]
