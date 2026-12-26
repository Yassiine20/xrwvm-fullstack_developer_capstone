import { useParams } from "react-router-dom";
import { useResource } from "../../api";
import positive from "../assets/positive.png";
import neutral from "../assets/neutral.png";
import negative from "../assets/negative.png";

const icons = { positive, neutral, negative };

export default function Dealer({ user }) {
  const { id } = useParams();
  const details = useResource("dealer/" + id);
  const feedback = useResource("reviews/dealer/" + id);
  const dealer = details.data?.dealer[0];
  const reviews = feedback.data?.reviews;
  if (!dealer) return <p>{details.error || "Loading dealership…"}</p>;
  return <>
    <a href="/dealers">← All dealerships</a>
    <div className="heading">
      <div><h1>{dealer.full_name}</h1>
        <p>{dealer.address}, {dealer.city}, {dealer.state} {dealer.zip}</p>
      </div>
      {user && <a className="action" href={`/postreview/${id}`}>Post Review</a>}
    </div>
    <h2>Customer reviews</h2>
    {feedback.error ? <p role="alert">{feedback.error}</p> :
      !reviews ? <p>Loading reviews…</p> : !reviews.length ? <p>No reviews yet.</p> :
      <div className="cards">{reviews.map(review =>
        <article key={review.id}>
          <div className="sentiment"><img alt="" src={icons[review.sentiment]} />{review.sentiment}</div>
          <p>{review.review}</p>
          <strong>{review.name}</strong>
          <div>{review.car_year} {review.car_make} {review.car_model}</div>
          <small>Purchased {review.purchase_date}</small>
        </article>
      )}</div>}
  </>;
}
