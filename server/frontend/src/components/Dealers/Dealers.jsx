import { useSearchParams } from "react-router-dom";
import { useResource } from "../../api";

export default function Dealers({ user }) {
  const [params, setParams] = useSearchParams();
  const state = params.get("state") || "";
  const all = useResource("get_dealers");
  const filtered = useResource(state ? "get_dealers/" + encodeURIComponent(state) : null);
  const states = [...new Set(all.data?.dealers.map(dealer => dealer.state))].sort();
  const dealers = (state ? filtered : all).data?.dealers;
  return <>
    <div className="heading">
      <div><h1>Dealerships</h1>
        <p>{dealers && `${dealers.length} ${dealers.length === 1 ? "location" : "locations"}`} {state && "in " + state}</p>
      </div>
      <label>Filter by state
        <select id="state" value={state} onChange={e => setParams(e.target.value ? { state: e.target.value } : {})}>
          <option value="">All States</option>
          {states.map(item => <option key={item}>{item}</option>)}
        </select>
      </label>
    </div>
    {all.error || filtered.error ? <p role="alert">{all.error || filtered.error}</p> :
      !dealers ? <p>Loading dealerships…</p> : !dealers.length ? <p>No dealerships in this state.</p> :
      <div className="directory">
        <table><thead><tr>
          <th>ID</th><th>Dealer Name</th><th>City</th><th>Address</th><th>ZIP</th><th>State</th>
          {user && <th>Review Dealer</th>}
        </tr></thead>
        <tbody>{dealers.map(dealer => <tr key={dealer.id}>
          <td>{dealer.id}</td>
          <td><a href={`/dealer/${dealer.id}`}>{dealer.full_name}</a></td>
          <td>{dealer.city}</td><td>{dealer.address}</td><td>{dealer.zip}</td><td>{dealer.state}</td>
          {user && <td><a href={`/postreview/${dealer.id}`}>Post Review</a></td>}
        </tr>)}</tbody></table>
      </div>}
  </>;
}
