
import { Route, Routes } from "react-router-dom";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Home from "./pages/Home";
import AdminLayout from "./layout/AdminLayout";
import Dashboard from "./pages/admin/Dashbaord";
import Products from "./pages/admin/Products";
import Categories from "./pages/admin/Categories";
import Orders from "./pages/admin/Orders";
import Customers from "./pages/admin/Customers";
import Navbar from "./component/common/Navbar";

function App() {
  return (
    <>

    <Navbar/>
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      <Route path="/admin" element={<AdminLayout />}>
        <Route index element={<Dashboard />} />
        <Route path="products" element={<Products />} />
        <Route path="categories" element={<Categories/>}/>
        <Route path="orders" element={<Orders/>}/>
        <Route path="customers" element={<Customers/>} />
      </Route>
    </Routes>
    </>
  );
}

export default App;
