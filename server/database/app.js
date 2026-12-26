const express = require('express');
const mongoose = require('mongoose');
const Reviews = require('./review');
const Dealerships = require('./dealership');
const { reviews } = require('./data/reviews.json');
const { dealerships } = require('./data/dealerships.json');

const app = express();
app.use(express.json({ type: ['application/json', 'text/plain'], limit: '32kb' }));

async function initialize(uri) {
  await mongoose.connect(uri, { serverSelectionTimeoutMS: 10000 });
  for (const [Model, rows] of [[Dealerships, dealerships], [Reviews, reviews]]) {
    await Model.init();
    await Model.bulkWrite(rows.map(row => ({
      updateOne: { filter: { id: row.id }, update: { $setOnInsert: row }, upsert: true }
    })));
  }
  const last = await Reviews.findOne().sort({ id: -1 });
  await mongoose.connection.collection('counters').updateOne(
    { _id: 'reviews' }, { $max: { value: last.id } }, { upsert: true }
  );
}

app.get('/', (req, res) => res.send('Welcome to the Mongoose API'));
app.get('/health', async (req, res) => {
  await mongoose.connection.db.command({ ping: 1 });
  res.json({ status: 'ok' });
});
app.param('id', (req, res, next, id) => {
  if (!/^[1-9]\d*$/.test(id) || !Number.isSafeInteger(Number(id))) {
    return res.status(400).json({ error: 'Invalid dealer ID' });
  }
  next();
});
app.get('/fetchReviews', async (req, res) => res.json(await Reviews.find()));
app.get('/fetchReviews/dealer/:id', async (req, res) => {
  res.json(await Reviews.find({ dealership: req.params.id }).sort({ id: -1 }));
});
app.get('/fetchDealers', async (req, res) => res.json(await Dealerships.find().sort({ id: 1 })));
app.get('/fetchDealers/:state', async (req, res) => {
  const filter = req.params.state === 'All' ? {} : { state: req.params.state };
  res.json(await Dealerships.find(filter).collation({ locale: 'en', strength: 2 }).sort({ id: 1 }));
});
app.get('/fetchDealer/:id', async (req, res) => {
  res.json(await Dealerships.find({ id: req.params.id }));
});

app.post('/insert_review', async (req, res) => {
  const data = req.body;
  if (!Number.isSafeInteger(Number(data?.dealership)) ||
      !['name', 'review', 'car_make', 'car_model', 'purchase_date'].every(
        key => typeof data[key] === 'string' && data[key].trim()
      ) || data.review.length > 2000 || typeof data.purchase !== 'boolean' ||
      !Number.isInteger(Number(data.car_year)) || data.car_year < 2015 || data.car_year > 2023) {
    return res.status(400).json({ error: 'Invalid review' });
  }
  if (!await Dealerships.exists({ id: Number(data.dealership) })) {
    return res.status(404).json({ error: 'Unknown dealer' });
  }
  const counter = await mongoose.connection.collection('counters').findOneAndUpdate(
    { _id: 'reviews' }, { $inc: { value: 1 } }, { returnDocument: 'after' }
  );
  const { name, dealership, review, purchase, purchase_date, car_make, car_model, car_year } = data;
  res.status(201).json(await Reviews.create({
    id: counter.value, name, dealership, review, purchase, purchase_date, car_make, car_model, car_year
  }));
});

app.use((error, req, res, next) => { // eslint-disable-line no-unused-vars
  if (error.status === 400 || error instanceof mongoose.Error.ValidationError) {
    return res.status(400).json({ error: 'Invalid request' });
  }
  console.error(error.name);
  res.status(503).json({ error: 'Database unavailable' });
});

if (require.main === module) {
  const uri = process.env.MONGODB_URI || 'mongodb://127.0.0.1:27017/dealershipsDB';
  const port = process.env.PORT || 3030;
  initialize(uri).then(() => app.listen(port, () => console.log('Listening on', port)))
    .catch(error => { console.error('Database startup failed', error.name); process.exit(1); });
}
module.exports = { app, initialize };
