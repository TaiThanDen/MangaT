const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const extension = join(__dirname, '..', 'mangat_extension');
const load = file => readFileSync(join(extension, file), 'utf8');

for (const {source, numbers, origins} of [
  {source: 'https://reader.example/books/night-train', numbers: ['117', '118'], origins: ['https://reader.example/*']},
  {source: 'https://manhwabuddy.com/manhwa/example', numbers: ['183'],
    origins: ['https://manhwabuddy.com/*', 'https://img03.manhwabuddy.com/*']}
]) {
  test(`the selected chapter range waits for site and image consent on ${new URL(source).hostname}`, async () => {
    const items = {};
    const granted = new Set(origins.slice(0, -1));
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
        async contains({origins: required}) {
          assert.deepEqual(Array.from(required), origins);
          return required.every(origin => granted.has(origin));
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
    await queue.handle({
      kind: 'web-batch-start',
      source,
      seriesSource: source,
      chapters: numbers.map(number => ({url: source + '/chapter-' + number}))
    });

    assert.equal(items.webChapterBatch.state, 'paused');
    assert.equal(items.webChapterBatch.awaitingAccess, true);
    assert.deepEqual(items.webChapterBatch.chapters.map(row => row.number), numbers);

    granted.add(origins.at(-1));
    onAccessAdded();
    await started;
    assert.equal(items.webChapterBatch.state, 'running');
    assert.equal(items.webChapterBatch.awaitingAccess, undefined);
    assert.deepEqual(items.webChapterBatch.chapters.map(row => row.number), numbers);
  });
}

for (const {recovered, paged, succeeds} of [
  {recovered: 2, paged: false, succeeds: false},
  {recovered: 3, paged: false, succeeds: true},
  {recovered: 1, paged: true, succeeds: false}
]) {
  test(paged ? 'A paginated webcomic cannot be saved as one chapter' :
    'AI rescan finds ' + recovered + ' of three declared pages', async () => {
    const url = 'https://reader.example/read';
    const nativeEvents = [];
    let finish;
    const done = new Promise(resolve => { finish = resolve; });
    const items = {};
    const storage = {
      async get(key) { return {[key]: structuredClone(items[key])}; },
      async set(changes) {
        Object.assign(items, structuredClone(changes));
        if (items.webChapterBatch?.state === 'done') finish(items.webChapterBatch);
      },
      async remove(key) { delete items[key]; }
    };
    const event = {addListener() {}};
    const closedTabs = [];
    const chrome = {tabs: {
      get: async () => ({url, id: 1, status: 'complete'}),
      create: async () => ({id: 1}),
      update: async () => {},
      remove: async id => { closedTabs.push(id); }
    },
      permissions: {onAdded: event, contains: async () => true}, storage: {local: storage, session: storage},
      alarms: {create: async () => {}, onAlarm: event}, runtime: {onStartup: event, onInstalled: event, getContexts: async () => ['popup']}};
    const describe = address => address ? {url: address, source: address} : null;
    const MTReader = {describe, batchOrigins: address => [new URL(address).origin + '/*'],
      assist: async () => ({readerToken: 'root'}),
      inspect: async (_id, target) => {
        assert.equal(nativeEvents.at(-1).kind, 'browser-capture-start');
        return {
          chapterPage: true,
          expectedTotal: target.readerToken || paged ? 0 : 3,
          pageNavigation: paged,
          pageGaps: !paged && !target.readerToken,
          pages: Array.from({length: paged ? 1 : target.readerToken ? recovered : 2},
            (_, index) => ({number: index + 1}))
        };
      }};
    let sent = 0;
    const MTTab = {sendImages: async snapshot => {
      assert.equal(snapshot.captureId, nativeEvents.at(-1).captureId);
      sent = snapshot.pages.length;
    }};
    const MT = {parsePage: () => null, loadSettings: async () => ({limit: 50}),
      sendNative: async message => { nativeEvents.push(message); }, sleep: async () => {}};
    const queue = vm.runInNewContext(load('web_batch.js') + '\nMTWebBatch', {
      URL, chrome, MT, MTTab, MTReader, console, crypto: {randomUUID: () => 'batch'}
    });
    await queue.handle(paged ? {kind: 'web-batch-start', source: url, chapters: [{url}]} :
      {kind: 'web-tab-import', source: url, tabId: 1});
    const batch = await done;
    assert.equal(batch.chapters[0].state, succeeds ? 'done' : 'failed');
    assert.equal(sent, succeeds ? recovered : 0);
    assert.deepEqual(closedTabs, paged ? [1] : []);
    assert.deepEqual(nativeEvents.map(event => event.kind), ['status', 'browser-capture-start',
      ...(succeeds ? [] : ['browser-capture-stop'])]);
  });
}

test('a chapter tab closes after the website redirects the download elsewhere', async () => {
  const source = 'https://reader.example/books/train';
  const url = source + '/chapter-1';
  const items = {};
  const closedTabs = [];
  let finish;
  const done = new Promise(resolve => { finish = resolve; });
  const storage = {
    async get(key) { return {[key]: structuredClone(items[key])}; },
    async set(changes) {
      Object.assign(items, structuredClone(changes));
      if (items.webChapterBatch?.state === 'done') finish(items.webChapterBatch);
    },
    async remove(key) { delete items[key]; }
  };
  const event = {addListener() {}};
  const chrome = {
    tabs: {
      create: async () => ({id: 2}),
      get: async () => ({id: 2, status: 'complete', url: 'https://other.example/sign-in'}),
      update: async () => {},
      remove: async id => { closedTabs.push(id); }
    },
    storage: {local: storage, session: storage},
    permissions: {contains: async () => true, onAdded: event},
    alarms: {create: async () => {}, onAlarm: event},
    runtime: {onStartup: event, onInstalled: event}
  };
  const MT = {parsePage: () => null, loadSettings: async () => ({limit: 50}), sendNative: async () => {}, sleep: async () => {}};
  const queue = vm.runInNewContext(load('reader_tab.js') + load('web_batch.js') + '\nMTWebBatch', {
    URL, chrome, MT, console, crypto: {randomUUID: () => 'batch'}
  });
  await queue.handle({kind: 'web-batch-start', source, chapters: [{url}]});
  const batch = await done;
  assert.equal(batch.chapters[0].state, 'failed');
  assert.match(batch.chapters[0].error, /chuyển hướng/);
  assert.deepEqual(closedTabs, [2]);
  assert.equal(items.webChapterBatchTab, undefined);
});
