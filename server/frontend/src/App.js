import { Routes, Route, Navigate } from "react-router-dom";
import Login from "./components/Login/Login";
import Register from "./components/Register/Register";
import Dealers from "./components/Dealers/Dealers";
import Dealer from "./components/Dealers/Dealer";
import PostReview from "./components/Dealers/PostReview";
import Header from "./components/Header/Header";
import { useResource } from "./api";
import "./components/Dealers/Dealers.css";

export default function App() {
  const { data, error } = useResource("session");
  if (!data) return <main>{error || "Loading…"}</main>;
  const user = data.userName;
  return <>
    <Header user={user} />
    <main>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/dealers" element={<Dealers user={user} />} />
        <Route path="/dealer/:id" element={<Dealer user={user} />} />
        <Route path="/postreview/:id" element={user ? <PostReview /> : <Navigate replace to="/login" />} />
      </Routes>
    </main>
  </>;
}
