const { test } = require('node:test');
const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const mongoose = require('mongoose');
const { app, initialize } = require('./app');

test('Mongo seed, lookup, filtering, concurrent writes and restart', async (t) => {
  const uri = 'mongodb://127.0.0.1:27017/test_' + randomUUID();
  await initialize(uri);
  const server = app.listen(0, '127.0.0.1');
  await new Promise(resolve => server.once('listening', resolve));
  t.after(async () => {
    server.close();
    await mongoose.connection.dropDatabase();
    await mongoose.disconnect();
  });
  const url = 'http://127.0.0.1:' + server.address().port;
  const get = async path => (await fetch(url + path)).json();
  assert.equal((await get('/fetchDealers')).length, 50);
  assert.deepEqual((await get('/fetchDealers/Kansas')).map(d => d.id), [8]);
  assert.equal((await get('/fetchDealer/8'))[0].city, 'Topeka');
  assert.equal((await fetch(url + '/fetchDealer/bad')).status, 400);
  const review = { name: 'Test', dealership: 8, review: 'Excellent', purchase: true,
    purchase_date: '2023-01-01', car_make: 'Audi', car_model: 'A4', car_year: 2021 };
  const post = body => fetch(url + '/insert_review', { method: 'POST',
    headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  assert.equal((await post({})).status, 400);
  assert.equal((await post({ ...review, dealership: 999 })).status, 404);
  const results = await Promise.all([post(review), post(review)]);
  assert.ok(results.every(r => r.status === 201));
  await mongoose.disconnect();
  await initialize(uri);
  const saved = await get('/fetchReviews/dealer/8');
  assert.equal(saved.length, 2);
  assert.notEqual(saved[0].id, saved[1].id);
  assert.equal((await get('/fetchReviews')).length, 52);
});
