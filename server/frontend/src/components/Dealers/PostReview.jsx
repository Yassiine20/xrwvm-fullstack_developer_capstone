import { useParams } from "react-router-dom";
import { useState } from "react";
import { useResource, useSubmission } from "../../api";

export default function PostReview() {
  const { id } = useParams();
  const dealer = useResource("dealer/" + id);
  const cars = useResource("get_cars");
  const [make, setMake] = useState("");
  const { submit, busy, error } = useSubmission("add_review", "/dealer/" + id);
  if (!dealer.data || !cars.data) return <p>{dealer.error || cars.error || "Loading…"}</p>;
  const models = [...new Set(cars.data.CarModels.filter(car => car.CarMake === make).map(car => car.CarModel))];
  return <form className="panel wide" onSubmit={e => submit(e, { dealership: id, purchase: true })}>
    <a href={`/dealer/${id}`}>← {dealer.data.dealer[0].full_name}</a>
    <h1>Post Review</h1>
    <label>Your review<textarea name="review" id="review" rows="4" required maxLength="2000" /></label>
    <div className="pair">
      <label>Car Make<select name="car_make" required value={make} onChange={e => setMake(e.target.value)}>
        <option value="">Select make</option>
        {cars.data.CarMakes.map(item => <option key={item}>{item}</option>)}
      </select></label>
      <label>Car Model<select key={make} name="car_model" disabled={!make} required>
        <option value="">Select model</option>
        {models.map(item => <option key={item}>{item}</option>)}
      </select></label>
      <label>Car Year<input type="number" name="car_year" min="2015" max="2023" required /></label>
      <label>Purchase Date<input type="date" name="purchase_date" max={new Date().toISOString().slice(0, 10)} required /></label>
    </div>
    {error && <p role="alert">{error}</p>}
    <button disabled={busy}>Post Review</button>
  </form>;
}
