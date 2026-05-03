import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import MainLayout from "./components/Layout/MainLayout";
import Login from "./pages/auth/Login";
import Logout from "./pages/auth/Logout";
import Dashboard from "./pages/dashboard/Dashboard";
import PatientsIndex from "./pages/patients/Index";
import PatientsNew from "./pages/patients/New";
import PatientsEdit from "./pages/patients/Edit";
import PatientsDetail from "./pages/patients/Detail";
import AppointmentsIndex from "./pages/appointments/Index";
import AppointmentsNew from "./pages/appointments/New";
import AppointmentsEdit from "./pages/appointments/Edit";
import Consultation from "./pages/clinical/Consultation";
import Prescription from "./pages/clinical/Prescription";
import PharmacyIndex from "./pages/pharmacy/Index";
import PharmacyDispense from "./pages/pharmacy/Dispense";
import NewDispensing from "./pages/pharmacy/NewDispensing";
import Settings from "./pages/settings/Settings";
import HospitalProfile from "./pages/settings/hospital/HospitalProfile";
import Departments from "./pages/settings/hospital/Departments";
import HospitalSettings from "./pages/settings/hospital/HospitalSettings";
import UsersIndex from "./pages/settings/users/Index";
import UsersNew from "./pages/settings/users/New";
import UsersEdit from "./pages/settings/users/Edit";
import UsersDetail from "./pages/settings/users/Detail";
import RolesPermissions from "./pages/settings/roles/RolesPermissions";
import Taxes from "./pages/settings/taxes/Taxes";
import PaymentMethods from "./pages/settings/taxes/PaymentMethods";
import Services from "./pages/settings/Services";
import ConsultationFees from "./pages/settings/ConsultationFees";
import DrugCategories from "./pages/settings/DrugCategories";
import Suppliers from "./pages/settings/Suppliers";
import Discounts from "./pages/settings/Discounts";

function PrivateRoute({ children }) {
  const { token } = useAuth();
  return token ? children : <Navigate to="/login" replace />;
}

const Placeholder = ({ title }) => <div>{title} (Phase Pending)</div>;

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/logout" element={<Logout />} />
      <Route
        path="/"
        element={
          <PrivateRoute>
            <MainLayout />
          </PrivateRoute>
        }
      >
        <Route index element={<Dashboard />} />
        <Route path="patients" element={<PatientsIndex />} />
        <Route path="patients/new" element={<PatientsNew />} />
        <Route path="patients/:id" element={<PatientsDetail />} />
        <Route path="patients/:id/edit" element={<PatientsEdit />} />
        <Route path="appointments" element={<AppointmentsIndex />} />
        <Route path="appointments/new" element={<AppointmentsNew />} />
        <Route path="appointments/:id/edit" element={<AppointmentsEdit />} />
        <Route path="clinical" element={<Consultation />} />
        <Route path="clinical/prescriptions" element={<Prescription />} />
        <Route path="pharmacy" element={<PharmacyIndex />} />
        <Route path="pharmacy/dispense" element={<PharmacyDispense />} />
        <Route path="pharmacy/new-dispensing" element={<NewDispensing />} />
        <Route path="laboratory" element={<Placeholder title="Laboratory" />} />
        <Route path="wards" element={<Placeholder title="Wards" />} />
        <Route path="billing" element={<Placeholder title="Billing" />} />
        <Route path="reports" element={<Placeholder title="Reports" />} />
        <Route path="settings" element={<Settings />}>
          <Route path="hospital/profile" element={<HospitalProfile />} />
          <Route path="hospital/departments" element={<Departments />} />
          <Route path="hospital/settings" element={<HospitalSettings />} />
          <Route path="users" element={<UsersIndex />} />
          <Route path="users/new" element={<UsersNew />} />
          <Route path="users/:id" element={<UsersDetail />} />
          <Route path="users/:id/edit" element={<UsersEdit />} />
          <Route path="roles" element={<RolesPermissions />} />
          <Route path="clinical/services" element={<Services />} />
          <Route path="clinical/consultation-fees" element={<ConsultationFees />} />
          <Route path="pharmacy/drug-categories" element={<DrugCategories />} />
          <Route path="pharmacy/suppliers" element={<Suppliers />} />
          <Route path="taxes" element={<Taxes />} />
          <Route path="discounts" element={<Discounts />} />
          <Route path="payment-methods" element={<PaymentMethods />} />
        </Route>
      </Route>
    </Routes>
  );
}
