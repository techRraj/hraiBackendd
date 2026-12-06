import { createBrowserRouter, Navigate } from "react-router-dom";
import { AppLayout } from "../components/layout/AppLayout";
import { ProtectedRoute } from "../components/ProtectedRoute";
import LoginPage from "../pages/LoginPage";
import DashboardPage from "../pages/DashboardPage";
import EmployeesPage from "../pages/EmployeesPage";
import DepartmentsPage from "../pages/DepartmentsPage";
import AttendancePage from "../pages/AttendancePage";
import LeavePage from "../pages/LeavePage";
import PayrollPage from "../pages/PayrollPage";
import RecruitmentPage from "../pages/RecruitmentPage";
import NotFoundPage from "../pages/NotFoundPage";

export const router = createBrowserRouter([
  { path: "/login", element: <LoginPage /> },
  {
    element: <ProtectedRoute />,
    children: [
      {
        element: <AppLayout />,
        children: [
          { path: "/", element: <DashboardPage /> },
          { path: "/employees", element: <EmployeesPage /> },
          { path: "/departments", element: <DepartmentsPage /> },
          { path: "/attendance", element: <AttendancePage /> },
          { path: "/leave", element: <LeavePage /> },
          { path: "/payroll", element: <PayrollPage /> },
          { path: "/recruitment", element: <RecruitmentPage /> },
        ],
      },
    ],
  },
  { path: "*", element: <NotFoundPage /> },
]);