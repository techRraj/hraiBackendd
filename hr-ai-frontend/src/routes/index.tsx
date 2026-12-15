import { createBrowserRouter } from "react-router-dom";
import { AppLayout } from "../components/layout/AppLayout";
import { ProtectedRoute } from "../components/ProtectedRoute";
import { RequireRole } from "../components/RequireRole";
import LoginPage from "../pages/LoginPage";
import ForbiddenPage from "../pages/ForbiddenPage";
import DashboardPage from "../pages/DashboardPage";
import EmployeesPage from "../pages/EmployeesPage";
import EmployeeDetailPage from "../pages/EmployeeDetailPage";
import DepartmentsPage from "../pages/DepartmentsPage";
import AttendancePage from "../pages/AttendancePage";
import LeavePage from "../pages/LeavePage";
import PayrollPage from "../pages/PayrollPage";
import RecruitmentPage from "../pages/RecruitmentPage";
import ScreeningPage from "../pages/ScreeningPage";
import UsersPage from "../pages/UsersPage";
import SettingsPage from "../pages/me/SettingsPage";
import AuditPage from "../pages/AuditPage";
import MyProfilePage from "../pages/me/MyProfilePage";
import MyAttendancePage from "../pages/me/MyAttendancePage";
import MyLeavePage from "../pages/me/MyLeavePage";
import MyPayslipsPage from "../pages/me/MyPayslipsPage";
import NotFoundPage from "../pages/NotFoundPage";
import AssistantPage from "../pages/AssistantPage";

export const router = createBrowserRouter([
  { path: "/login", element: <LoginPage /> },
  {
    element: <ProtectedRoute />,
    children: [
      {
        element: <AppLayout />,
        children: [
          { path: "/", element: <DashboardPage /> },
          { path: "/forbidden", element: <ForbiddenPage /> },
           { path: "/assistant", element: <AssistantPage /> }, // <-- ADD THIS

          // Admin/HR only
          {
            element: <RequireRole allowed={["admin", "hr"]} />,
            children: [
                 

              { path: "/employees", element: <EmployeesPage /> },
              { path: "/employees/:id", element: <EmployeeDetailPage /> },
              { path: "/departments", element: <DepartmentsPage /> },
              { path: "/attendance", element: <AttendancePage /> },
              { path: "/payroll", element: <PayrollPage /> },
              { path: "/recruitment", element: <RecruitmentPage /> },
              { path: "/screening", element: <ScreeningPage /> },
              { path: "/settings", element: <SettingsPage /> },
            ],
          },

          // Manager can approve leave
          {
            element: <RequireRole allowed={["admin", "hr", "manager"]} />,
            children: [{ path: "/leave", element: <LeavePage /> }],
          },

          // Admin-only
          {
            element: <RequireRole allowed={["admin"]} />,
            children: [
              { path: "/users", element: <UsersPage /> },
              { path: "/audit", element: <AuditPage /> },
            ],
          },

          // Self-service (all roles)
          { path: "/me/profile", element: <MyProfilePage /> },
          { path: "/me/attendance", element: <MyAttendancePage /> },
          { path: "/me/leave", element: <MyLeavePage /> },
          { path: "/me/payslips", element: <MyPayslipsPage /> },
        ],
      },
    ],
  },
  { path: "*", element: <NotFoundPage /> },
]);