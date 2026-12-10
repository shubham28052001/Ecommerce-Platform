
import { useContext } from "react";
import { Link, Outlet, useNavigate } from "react-router-dom";
import { AuthContext } from "../context/AuthContext";
import AdminSidebar from "../component/admin/AdminSidebar";

function AdminLayout() {
  const { logout } = useContext(AuthContext);
  const navigate = useNavigate();

  const handleLogout = async () => {
    try {
      await logout();
    } catch (error) {
      console.error("Admin logout failed:", error);
    } finally {
      navigate("/login", { replace: true });
    }
  };

  return (
    <div className="flex min-h-screen bg-gray-100">

      <AdminSidebar />

      <div className="flex-1 min-w-0">
        <header className="sticky top-0 z-20 flex h-16 items-center justify-end gap-6 border-b border-gray-200 bg-white px-8 shadow-sm">
          <Link
            to="/"
            className="font-medium text-gray-700 transition hover:text-gray-950"
          >
            Go to Store
          </Link>
          <button
            type="button"
            onClick={handleLogout}
            className="font-medium text-red-600 transition hover:text-red-700"
          >
            Logout
          </button>
        </header>
        <main className="p-8">
          <Outlet />
        </main>

      </div>

    </div>
  );
}

export default AdminLayout;
