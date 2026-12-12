const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const extension = join(__dirname, '..', 'mangat_extension');
const load = file => readFileSync(join(extension, file), 'utf8');

test('a first click queues the precise chapter range before site consent', async () => {
  const items = {};
  let granted = false;
  let onAccessAdded;
  let startNative;
  const started = new Promise(resolve => { startNative = resolve; });
  const ignore = {addListener() {}};
  const storage = {
    async get(key) { return {[key]: structuredClone(items[key])}; },
    async set(changes) { Object.assign(items, structuredClone(changes)); },
    async remove(key) { delete items[key]; }
  };
  const chrome = {
    storage: {local: storage, session: storage},
    permissions: {
      async contains({origins}) {
        assert.deepEqual(Array.from(origins), ['https://reader.example/*']);
        return granted;
      },
      onAdded: {addListener(listener) { onAccessAdded = listener; }}
    },
    alarms: {async create() {}, onAlarm: ignore},
    runtime: {onStartup: ignore, onInstalled: ignore}
  };
  const MT = {
    parsePage: () => null,
    loadSettings: async () => ({limit: 100}),
    sendNative: () => {
      startNative();
      return new Promise(() => {});
    }
  };
  const queue = vm.runInNewContext(load('reader_tab.js') + load('web_batch.js') + '\nMTWebBatch', {
    URL, chrome, MT, console, crypto: {randomUUID: () => 'batch'}
  });
  const source = 'https://reader.example/books/night-train';
  await queue.handle({
    kind: 'web-batch-start',
    source,
    seriesSource: source,
    chapters: ['117', '118'].map(number => ({url: source + '/chapter-' + number}))
  });

  assert.equal(items.webChapterBatch.state, 'paused');
  assert.equal(items.webChapterBatch.awaitingAccess, true);
  assert.deepEqual(items.webChapterBatch.chapters.map(row => row.number), ['117', '118']);

  granted = true;
  onAccessAdded();
  await started;
  assert.equal(items.webChapterBatch.state, 'running');
  assert.equal(items.webChapterBatch.awaitingAccess, undefined);
  assert.deepEqual(items.webChapterBatch.chapters.map(row => row.number), ['117', '118']);
});
