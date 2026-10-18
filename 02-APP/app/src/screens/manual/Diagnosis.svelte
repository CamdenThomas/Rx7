<!--
  Diagnosis (00-library L4, D-574): symptom, cause, check and remedy, by system, as the manuals
  and bulletins give them for this car (00-CAR diagnosis, `manual.diagnosis` in rx7.py's export).
  Another year's rows and the unchecked ones are held back underneath, as on Specs.
-->
<script lang="ts">
  import { Search } from '@lucide/svelte';
  import type { Manual, ManualDiagnosis } from '../../lib/model';
  import { sources, system } from '../../lib/manual';
  import { app } from '../../lib/app.svelte';
  import Held from './Held.svelte';
  import PartLink from '../../components/PartLink.svelte';

  let { m }: { m: Manual } = $props();

  let q = $state('');
  let sys = $state('');

  const rows = $derived(m.diagnosis ?? []);
  const name = (id: string) => system(id)?.name ?? (id || 'General');
  const systems = $derived([...new Set(rows.map((d) => d.system))].sort((a, b) => name(a).localeCompare(name(b))));
  const words = $derived(q.toLowerCase().split(/\s+/).filter(Boolean));
  const hay = (d: ManualDiagnosis) => [d.symptom, d.cause, d.check, d.remedy, d.note, name(d.system)].join(' ').toLowerCase();
  const shown = $derived(rows.filter((d) => (!sys || d.system === sys) && words.every((w) => hay(d).includes(w))));
  const groups = $derived(
    [...new Set(shown.map((d) => d.system))]
      .sort((a, b) => name(a).localeCompare(name(b)))
      .map((s) => ({ id: s, rows: shown.filter((d) => d.system === s) })),
  );
  const held = $derived(m.held.filter((h) => h.table === 'diagnosis'));

  function open(e: MouseEvent, url: string) {
    if (!url) return;
    e.preventDefault();
    app.platform?.open(url);
  }
</script>

<div class="bar">
  <label class="find">
    <Search size={15} />
    <input class="input" type="search" placeholder="Find a symptom" bind:value={q} aria-label="Find a symptom" />
  </label>
  <div class="cats" role="group" aria-label="System">
    <button class="chip" class:solid={!sys} onclick={() => (sys = '')}>All {rows.length}</button>
    {#each systems as s (s)}
      <button class="chip" class:solid={sys === s} onclick={() => (sys = sys === s ? '' : s)}>{name(s)}</button>
    {/each}
  </div>
</div>

{#if !groups.length}
  <p class="muted">{rows.length ? 'No symptom matches.' : 'No diagnosis rows yet.'}</p>
{/if}

{#each groups as g (g.id)}
  <section class="group">
    <h2>{name(g.id)} <span class="faint">{g.rows.length}</span></h2>
    <div class="panel rows">
      {#each g.rows as d (d.id)}
        <div class="row">
          <p class="symptom">{d.symptom}{#if d.part}<span class="faint">&nbsp;· <PartLink id={d.part} /></span>{/if}</p>
          <dl>
            {#if d.cause}<dt>Cause</dt><dd>{d.cause}</dd>{/if}
            {#if d.check}<dt>Check</dt><dd>{d.check}</dd>{/if}
            {#if d.remedy}<dt>Remedy</dt><dd>{d.remedy}</dd>{/if}
            {#if d.note}<dt>Note</dt><dd class="note">{d.note}</dd>{/if}
          </dl>
          <span class="src">
            {#each sources(d.source) as x (x.id)}
              <a class="id" href={x.url || undefined} title={[x.title, d.page].filter(Boolean).join(' · ')} onclick={(e) => open(e, x.url)}>{x.id}</a>
            {/each}
            {#if d.page}<span class="faint small">{d.page}</span>{/if}
          </span>
        </div>
      {/each}
    </div>
  </section>
{/each}

<Held rows={held} what="diagnosis rows" />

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
  .group {
    margin-bottom: 22px;
  }
  h2 {
    font-size: 15px;
    margin: 0 0 8px;
  }
  .rows {
    padding: 0 16px;
  }
  .row {
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 12px 0;
    border-top: 1px solid var(--line-soft);
  }
  .row:first-child {
    border-top: 0;
  }
  .symptom {
    font-weight: 560;
    font-size: 14px;
    margin: 0;
  }
  dl {
    display: grid;
    grid-template-columns: 70px minmax(0, 1fr);
    gap: 3px 12px;
    margin: 0;
    font-size: 13.5px;
  }
  dt {
    color: var(--text-3);
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    padding-top: 1px;
  }
  dd {
    margin: 0;
    line-height: 1.45;
  }
  .note {
    color: var(--text-3);
  }
  .src {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: baseline;
  }
  .small {
    font-size: 12px;
  }
</style>
