import { useSubmission } from "../../api";

export default function Header({ user }) {
  const { submit, busy, error } = useSubmission("logout", "/");
  return <header>
    <nav aria-label="Main">
      <a className="brand" href="/">Cars Dealership</a>
      <a href="/">Home</a>
      <a className="active" href="/dealers">Dealerships</a>
      <a href="/about">About Us</a>
      <a href="/contact">Contact Us</a>
      <div className="account">
        {user ? <form onSubmit={submit}><strong>{user}</strong>
          <button disabled={busy}>Logout</button></form> :
          <><a href="/login">Login</a><a className="action" href="/register">Register</a></>}
      </div>
    </nav>
    {error && <p role="alert">{error}</p>}
  </header>;
}
