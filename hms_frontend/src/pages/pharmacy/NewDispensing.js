import React, { useEffect, useState } from "react";
import { cancelDispensing, completeDispensing, createDispensing, getDispensing, getDrugs, getPendingPrescriptions, getPrescriptionItems } from "../../services/pharmacy";

const emptyLine = { prescription_item: "", drug: "", batch: "", quantity_requested: 1, quantity_dispensed: 0, unit_price: "0.00", notes: "" };

export default function NewDispensing() {
  const [pending, setPending] = useState([]);
  const [drugs, setDrugs] = useState([]);
  const [prescriptionItems, setPrescriptionItems] = useState([]);
  const [rows, setRows] = useState([]);
  const [globalError, setGlobalError] = useState("");
  const [errors, setErrors] = useState({});
  const [form, setForm] = useState({ prescription: "", notes: "", item_inputs: [{ ...emptyLine }] });

  const load = async () => {
    try {
      const [p, d, r] = await Promise.all([getPendingPrescriptions(), getDrugs({ is_active: true }), getDispensing({})]);
      setPending(p.data.data || []);
      setDrugs(d.data.results || d.data.data || []);
      setRows(r.data.results || r.data.data || []);
    } catch (error) {
      setGlobalError(error.response?.data?.message || "Something went wrong");
    }
  };

  useEffect(() => { load(); }, []);

  useEffect(() => {
    (async () => {
      if (!form.prescription) {
        setPrescriptionItems([]);
        return;
      }
      const r = await getPrescriptionItems(form.prescription);
      setPrescriptionItems(r.data.results || r.data.data || []);
    })();
  }, [form.prescription]);

  const setLine = (idx, key, value) => {
    const next = [...form.item_inputs];
    next[idx] = { ...next[idx], [key]: value };
    setForm({ ...form, item_inputs: next });
  };

  const addLine = () => setForm({ ...form, item_inputs: [...form.item_inputs, { ...emptyLine }] });
  const removeLine = (idx) => setForm({ ...form, item_inputs: form.item_inputs.filter((_, i) => i !== idx) });

  const submit = async () => {
    if (!form.prescription) {
      setGlobalError("Prescription is required");
      return;
    }
    if (form.item_inputs.length === 0) {
      setGlobalError("At least one dispensing item is required");
      return;
    }
    try {
      setErrors({});
      await createDispensing(form);
      setGlobalError("");
      setForm({ prescription: "", notes: "", item_inputs: [{ ...emptyLine }] });
      load();
    } catch (error) {
      if (error.response?.data?.errors) setErrors(error.response.data.errors);
      else setGlobalError(error.response?.data?.message || "Something went wrong");
    }
  };

  return (
    <div>
      <h2>New Dispensing</h2>
      {globalError && <p>{globalError}</p>}

      <label>Prescription</label>
      <select value={form.prescription} onChange={(e) => setForm({ ...form, prescription: e.target.value })}>
        <option value="">Select pending prescription</option>
        {pending.map((p) => (
          <option key={p.id} value={p.id}>{p.prescription_number}</option>
        ))}
      </select>

      <label>Notes</label>
      <textarea value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />

      <h3>Dispensing Items</h3>
      {form.item_inputs.map((line, idx) => (
        <div key={idx} style={{ border: "1px solid #ddd", padding: 8, marginBottom: 8 }}>
          <select value={line.prescription_item} onChange={(e) => {
            const val = e.target.value;
            const item = prescriptionItems.find((x) => String(x.id) === val);
            setLine(idx, "prescription_item", val);
            if (item) {
              setLine(idx, "quantity_requested", item.quantity);
              setLine(idx, "quantity_dispensed", item.quantity);
              setLine(idx, "drug", line.drug);
            }
          }}>
            <option value="">Prescription Item (optional)</option>
            {prescriptionItems.map((i) => (
              <option key={i.id} value={i.id}>{i.drug_name} ({i.quantity})</option>
            ))}
          </select>

          <select value={line.drug} onChange={(e) => setLine(idx, "drug", e.target.value)}>
            <option value="">Drug</option>
            {drugs.map((d) => (
              <option key={d.id} value={d.id}>{d.drug_code} - {d.name}</option>
            ))}
          </select>

          <input type="number" min="1" value={line.quantity_requested} onChange={(e) => setLine(idx, "quantity_requested", Number(e.target.value))} />
          <input type="number" min="0" value={line.quantity_dispensed} onChange={(e) => setLine(idx, "quantity_dispensed", Number(e.target.value))} />
          <input type="number" step="0.01" value={line.unit_price} onChange={(e) => setLine(idx, "unit_price", e.target.value)} />
          <textarea placeholder="Line notes" value={line.notes} onChange={(e) => setLine(idx, "notes", e.target.value)} />
          <button onClick={() => removeLine(idx)} disabled={form.item_inputs.length === 1}>Remove</button>
        </div>
      ))}
      <button onClick={addLine}>Add Line</button>
      <button onClick={submit}>Create Dispensing</button>
      {errors.detail && <p>{errors.detail[0]}</p>}

      <h3>Dispensing History</h3>
      <table>
        <thead><tr><th>No</th><th>Prescription</th><th>Status</th><th>Total</th><th>Date</th><th>Actions</th></tr></thead>
        <tbody>
          {rows.length === 0 ? (
            <tr><td colSpan="6">No records</td></tr>
          ) : rows.map((r) => (
            <tr key={r.id}>
              <td>{r.dispense_number}</td>
              <td>{r.prescription_number}</td>
              <td>{r.status}</td>
              <td>{r.total_amount}</td>
              <td>{r.dispensed_at}</td>
              <td>
                <button onClick={async () => { await completeDispensing(r.id); load(); }}>Complete</button>
                <button onClick={async () => { await cancelDispensing(r.id); load(); }}>Cancel</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
