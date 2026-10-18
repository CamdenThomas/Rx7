<!--
  References (00-library L4, D-574): every document the record was read from - its source, whom
  it describes, how much of it was read and how - and, opened, each page with the rows its facts
  became. All of it is `manual.references` in rx7.py's export (00-CAR docs, pages, sources).
-->
<script lang="ts">
  import { Search } from '@lucide/svelte';
  import type { Manual, ManualRef } from '../../lib/model';
  import { app } from '../../lib/app.svelte';
  import { href } from '../../lib/router.svelte';

  let { m }: { m: Manual } = $props();

  let q = $state('');
  let scope = $state('');

  const SCOPE: Record<string, string> = { 'this-car': 'This car', 'other-year': 'Other years', 'other-model': 'Other models', mixed: 'Mixed' };
  const STATUS: Record<string, string> = {
    parsed: 'read', cited: 'cited', held: 'held back', indexed: 'described', duplicate: 'duplicate', empty: 'empty', skipped: 'not read by ruling', open: 'unread',
  };
  const refs = $derived(m.references ?? []);
  const scopes = $derived([...new Set(refs.map((r) => r.scope).filter(Boolean))].sort());
  const words = $derived(q.toLowerCase().split(/\s+/).filter(Boolean));
  const hay = (r: ManualRef) => [r.id, r.source, r.title, r.owner, r.scope].join(' ').toLowerCase();
  const shown = $derived(refs.filter((r) => (!scope || r.scope === scope) && words.every((w) => hay(r).includes(w))));
  const total = $derived(refs.reduce((n, r) => n + r.rows, 0));

  function target(t: string): string {
    const bits = t.split(':');
    const [area, table, key] = bits.length === 3 ? bits : ['00-CAR', bits[0], bits.slice(1).join(':')];
    return href({ name: 'row', area, table, key });
  }

  function open(e: MouseEvent, url: string) {
    if (!url) return;
    e.preventDefault();
    app.platform?.open(url);
  }
</script>

<div class="bar">
  <label class="find">
    <Search size={15} />
    <input class="input" type="search" placeholder="Find a document" bind:value={q} aria-label="Find a document" />
  </label>
  <div class="cats" role="group" aria-label="Whom it describes">
    <button class="chip" class:solid={!scope} onclick={() => (scope = '')}>All {refs.length}</button>
    {#each scopes as s (s)}
      <button class="chip" class:solid={scope === s} onclick={() => (scope = scope === s ? '' : s)}>{SCOPE[s] ?? s}</button>
    {/each}
  </div>
  <p class="faint small">{refs.length} documents · {total.toLocaleString('en-US')} rows of the record cite their pages</p>
</div>

{#if !shown.length}
  <p class="muted">No document matches.</p>
{/if}

<div class="panel rows">
  {#each shown as r (r.id)}
    <details class="doc">
      <summary class="row">
        <div class="what">
          <span class="item">{r.title || r.id}</span>
          <span class="note">{[r.id, r.source, SCOPE[r.scope] ?? r.scope, r.owner].filter(Boolean).join(' · ')}</span>
        </div>
        <span class="cov">
          {#each Object.entries(r.coverage) as [st, n] (st)}
            <span class="chip quiet" title={STATUS[st] ?? st}>{n} {STATUS[st] ?? st}</span>
          {/each}
        </span>
        <span class="v num">{r.rows} rows</span>
      </summary>
      <div class="pages">
        {#if r.url}<p class="small"><a href={r.url} onclick={(e) => open(e, r.url)}>{r.url.replace(/^https?:\/\/(www\.)?/, '')}</a></p>{/if}
        {#if r.file !== 'on-disk' && r.offline}<p class="faint small">Kept offline: {r.offline}</p>{/if}
        {#if !r.list.length}
          <p class="faint small">No row cites a page of it.</p>
        {/if}
        {#each r.list as p (p.n)}
          <div class="page-row">
            <span class="pg num">p.{p.printed || p.n}</span>
            <span class="topic">{p.topic}</span>
            <span class="targets">
              {#each p.rows as t (t)}
                <a class="id" href={target(t)}>{t.split(':').slice(-1)[0]}</a>
              {/each}
            </span>
          </div>
        {/each}
      </div>
    </details>
  {/each}
</div>

<style>
  .bar {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-bottom: 18px;
  }
  .find {
    position: relative;
    display: flex;
    align-items: center;
    max-width: 420px;
    color: var(--text-3);
  }
  .find :global(svg) {
    position: absolute;
    left: 11px;
  }
  .find .input {
    width: 100%;
    padding-left: 34px;
  }
  .cats {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .cats .chip {
    cursor: pointer;
  }
  .small {
    font-size: 12.5px;
    margin: 0;
  }
  .rows {
    padding: 0 16px;
  }
  .doc {
    border-top: 1px solid var(--line-soft);
  }
  .doc:first-child {
    border-top: 0;
  }
  .row {
    display: grid;
    grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr) 90px;
    gap: 6px 16px;
    align-items: baseline;
    padding: 10px 0;
    cursor: pointer;
    list-style: none;
  }
  .row::-webkit-details-marker {
    display: none;
  }
  .what {
    display: flex;
    flex-direction: column;
    gap: 3px;
    min-width: 0;
  }
  .item {
    font-weight: 560;
    font-size: 14px;
  }
  .note {
    color: var(--text-3);
    font-size: 12.5px;
    line-height: 1.45;
  }
  .cov {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
  }
  .v {
    font-size: 13px;
    text-align: right;
  }
  .pages {
    display: flex;
    flex-direction: column;
    gap: 2px;
    padding: 0 0 12px;
  }
  .page-row {
    display: grid;
    grid-template-columns: 64px minmax(0, 1fr) minmax(0, 1.2fr);
    gap: 4px 12px;
    align-items: baseline;
    padding: 4px 0;
    border-top: 1px dashed var(--line-soft);
    font-size: 13px;
  }
  .topic {
    color: var(--text-2);
    min-width: 0;
  }
  .targets {
    display: flex;
    flex-wrap: wrap;
    gap: 4px 8px;
  }
  @media (max-width: 759px) {
    .row,
    .page-row {
      grid-template-columns: 1fr;
    }
    .v {
      text-align: left;
    }
  }
</style>
