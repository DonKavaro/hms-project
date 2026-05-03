import React, { useEffect, useState } from "react";
import { createDrug, createDrugCategory, createPurchase, createSupplier, getDrugCategories, getDrugs, getLowStock, getPurchases, getStock, getSuppliers } from "../../services/pharmacy";

export default function Index() {
  const [categories, setCategories] = useState([]);
  const [drugs, setDrugs] = useState([]);
  const [stock, setStock] = useState([]);
  const [lowStock, setLowStock] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [purchases, setPurchases] = useState([]);
  const [globalError, setGlobalError] = useState("");

  const [categoryForm, setCategoryForm] = useState({ name: "", description: "" });
  const [drugForm, setDrugForm] = useState({ name: "", generic_name: "", category: "", barcode: "", unit: "tablet", unit_price: "0.00", reorder_level: 10 });
  const [supplierForm, setSupplierForm] = useState({ name: "", contact_person: "", phone: "", email: "", address: "" });
  const [purchaseForm, setPurchaseForm] = useState({ supplier: "", drug: "", batch_number: "", expiry_date: "", quantity: 1, unit_cost: "0.00", received_date: "", notes: "" });

  const load = async () => {
    try {
      const [c, d, s, ls, sp, p] = await Promise.all([
        getDrugCategories({}),
        getDrugs({}),
        getStock({}),
        getLowStock(),
        getSuppliers({}),
        getPurchases({}),
      ]);
      setCategories(c.data.results || c.data.data || []);
      setDrugs(d.data.results || d.data.data || []);
      setStock(s.data.results || s.data.data || []);
      setLowStock(ls.data.data || []);
      setSuppliers(sp.data.results || sp.data.data || []);
      setPurchases(p.data.results || p.data.data || []);
    } catch (error) {
      setGlobalError(error.response?.data?.message || "Something went wrong");
    }
  };

  useEffect(()=>{ load(); }, []);

  return <div><h2>Pharmacy</h2>{globalError && <p>{globalError}</p>}
    <h3>Drug Categories</h3>
    <input placeholder="Category Name" value={categoryForm.name} onChange={(e)=>setCategoryForm({ ...categoryForm, name:e.target.value.trimStart() })} />
    <input placeholder="Description" value={categoryForm.description} onChange={(e)=>setCategoryForm({ ...categoryForm, description:e.target.value })} />
    <button onClick={async()=>{ if(!categoryForm.name.trim()) return setGlobalError("Category name required"); await createDrugCategory(categoryForm); setCategoryForm({ name:"", description:"" }); setGlobalError(""); load(); }}>Add Category</button>
    <ul>{categories.map((x)=><li key={x.id}>{x.name}</li>)}</ul>

    <h3>Drug Catalogue</h3>
    <input placeholder="Drug Name" value={drugForm.name} onChange={(e)=>setDrugForm({ ...drugForm, name:e.target.value.trimStart() })} />
    <input placeholder="Generic Name" value={drugForm.generic_name} onChange={(e)=>setDrugForm({ ...drugForm, generic_name:e.target.value.trimStart() })} />
    <select value={drugForm.category} onChange={(e)=>setDrugForm({ ...drugForm, category:e.target.value })}><option value="">Category</option>{categories.map((x)=><option key={x.id} value={x.id}>{x.name}</option>)}</select>
    <input placeholder="Barcode" value={drugForm.barcode} onChange={(e)=>setDrugForm({ ...drugForm, barcode:e.target.value.trim() })} />
    <select value={drugForm.unit} onChange={(e)=>setDrugForm({ ...drugForm, unit:e.target.value })}><option value="tablet">Tablet</option><option value="capsule">Capsule</option><option value="vial">Vial</option><option value="bottle">Bottle</option><option value="ampule">Ampule</option><option value="other">Other</option></select>
    <input type="number" step="0.01" value={drugForm.unit_price} onChange={(e)=>setDrugForm({ ...drugForm, unit_price:e.target.value })} />
    <input type="number" value={drugForm.reorder_level} onChange={(e)=>setDrugForm({ ...drugForm, reorder_level:Number(e.target.value) })} />
    <button onClick={async()=>{ if(!drugForm.name.trim()) return setGlobalError("Drug name required"); await createDrug(drugForm); setGlobalError(""); setDrugForm({ name:"", generic_name:"", category:"", barcode:"", unit:"tablet", unit_price:"0.00", reorder_level:10 }); load(); }}>Add Drug</button>
    <table><thead><tr><th>Code</th><th>Name</th><th>Category</th><th>Price</th><th>Reorder</th></tr></thead><tbody>{drugs.map((d)=><tr key={d.id}><td>{d.drug_code}</td><td>{d.name}</td><td>{d.category_name||"-"}</td><td>{d.unit_price}</td><td>{d.reorder_level}</td></tr>)}</tbody></table>

    <h3>Suppliers</h3>
    <input placeholder="Name" value={supplierForm.name} onChange={(e)=>setSupplierForm({ ...supplierForm, name:e.target.value.trimStart() })} />
    <input placeholder="Contact" value={supplierForm.contact_person} onChange={(e)=>setSupplierForm({ ...supplierForm, contact_person:e.target.value.trimStart() })} />
    <input placeholder="Phone" value={supplierForm.phone} onChange={(e)=>setSupplierForm({ ...supplierForm, phone:e.target.value.trim() })} />
    <input placeholder="Email" value={supplierForm.email} onChange={(e)=>setSupplierForm({ ...supplierForm, email:e.target.value.trim() })} />
    <input placeholder="Address" value={supplierForm.address} onChange={(e)=>setSupplierForm({ ...supplierForm, address:e.target.value })} />
    <button onClick={async()=>{ if(!supplierForm.name.trim()) return setGlobalError("Supplier name required"); await createSupplier(supplierForm); setSupplierForm({ name:"", contact_person:"", phone:"", email:"", address:"" }); setGlobalError(""); load(); }}>Add Supplier</button>

    <h3>Restock / Purchases</h3>
    <select value={purchaseForm.supplier} onChange={(e)=>setPurchaseForm({ ...purchaseForm, supplier:e.target.value })}><option value="">Supplier</option>{suppliers.map((s)=><option key={s.id} value={s.id}>{s.name}</option>)}</select>
    <select value={purchaseForm.drug} onChange={(e)=>setPurchaseForm({ ...purchaseForm, drug:e.target.value })}><option value="">Drug</option>{drugs.map((d)=><option key={d.id} value={d.id}>{d.drug_code} - {d.name}</option>)}</select>
    <input placeholder="Batch Number" value={purchaseForm.batch_number} onChange={(e)=>setPurchaseForm({ ...purchaseForm, batch_number:e.target.value.trim() })} />
    <input type="date" value={purchaseForm.expiry_date} onChange={(e)=>setPurchaseForm({ ...purchaseForm, expiry_date:e.target.value })} />
    <input type="number" value={purchaseForm.quantity} onChange={(e)=>setPurchaseForm({ ...purchaseForm, quantity:Number(e.target.value) })} />
    <input type="number" step="0.01" value={purchaseForm.unit_cost} onChange={(e)=>setPurchaseForm({ ...purchaseForm, unit_cost:e.target.value })} />
    <input type="date" value={purchaseForm.received_date} onChange={(e)=>setPurchaseForm({ ...purchaseForm, received_date:e.target.value })} />
    <textarea placeholder="Notes" value={purchaseForm.notes} onChange={(e)=>setPurchaseForm({ ...purchaseForm, notes:e.target.value })} />
    <button onClick={async()=>{ if(!purchaseForm.drug || !purchaseForm.received_date || !purchaseForm.expiry_date) return setGlobalError("Drug, expiry date and received date required"); await createPurchase(purchaseForm); setGlobalError(""); load(); }}>Record Purchase</button>
    <table><thead><tr><th>Purchase</th><th>Drug</th><th>Qty</th><th>Total</th><th>Date</th></tr></thead><tbody>{purchases.map((p)=><tr key={p.id}><td>{p.purchase_number}</td><td>{p.drug}</td><td>{p.quantity}</td><td>{p.total_cost}</td><td>{p.received_date}</td></tr>)}</tbody></table>

    <h3>Stock</h3>
    <table><thead><tr><th>Drug</th><th>Qty</th><th>Batch</th><th>Expiry</th></tr></thead><tbody>{stock.map((s)=><tr key={s.id}><td>{s.drug_name}</td><td>{s.quantity}</td><td>{s.batch_number||"-"}</td><td>{s.expiry_date||"-"}</td></tr>)}</tbody></table>
    <h4>Low Stock Alerts</h4>
    <ul>{lowStock.length===0 ? <li>No low stock items</li> : lowStock.map((s)=><li key={s.id}>{s.drug_name} ({s.quantity})</li>)}</ul>
  </div>;
}
