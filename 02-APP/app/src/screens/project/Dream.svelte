<!--
  The project's dream (01-engine D-829, 02-APP P56): the finished form, system by system, grouped by
  the wave that delivers it, each row's fate, what the earlier waves leave ready for it, the ruling
  that settled it and its cost - with each wave's cost summed. Reads (R6): <area> dream and zones,
  and the Process's waves (01-PROCESS, D-878).
-->
<script lang="ts">
  import { Search } from '@lucide/svelte';
  import { app } from '../../lib/app.svelte';
  import { router } from '../../lib/router.svelte';

  let { area }: { area: string } = $props();
  let q = $state('');
  let only = $state<string>('');

  const FATES = ['keep', 'remove', 'replace', 'add', 'option', 'avoid'] as const;
  const FATE_LABEL: Record<string, string> = {
    keep: 'keep', remove: 'remove', replace: 'replace', add: 'add', option: 'his call', avoid: 'rejected',
  };

  const table = (name: string) => app.snapshot?.tables.find((t) => t.area === area && t.table === name);
  const dream = $derived(table('dream'));
  const waves = $derived(app.snapshot?.tables.find((t) => t.area === '01-PROCESS' && t.table === 'waves'));
  const zones = $derived(table('zones'));

  type Row = Record<string, string>;
  const asRows = (t: { columns: string[]; rows: string[][] } | undefined): Row[] =>
    t ? t.rows.map((r) => Object.fromEntries(t.columns.map((c, i) => [c, r[i] ?? '']))) : [];

  const all = $derived(asRows(dream));
  const waveRows = $derived(asRows(waves));
  const zoneOrder = $derived(new Map(asRows(zones).map((z, i) => [z.id, i])));
  const zoneName = $derived(new Map(asRows(zones).map((z) => [z.id, z.name])));

  const shown = $derived.by(() => {
    const t = q.trim().toLowerCase();
    return all.filter((r) => (!only || r.fate === only) && (!t || Object.values(r).join(' ').toLowerCase().includes(t)));
  });

  const num = (v: string) => (v === '' || isNaN(Number(v)) ? 0 : Number(v));
  const money = (lo: number, hi: number) =>
    !lo && !hi ? '' : lo === hi ? `$${lo.toLocaleString()}` : `$${lo.toLocaleString()}–${hi.toLocaleString()}`;

  const groups = $derived.by(() => {
    const ids = waveRows.map((w) => w.id);
    for (const r of shown) if (!ids.includes(r.wave)) ids.push(r.wave);
    return ids
      .map((id) => {
        const w = waveRows.find((x) => x.id === id);
        const rows = shown
          .filter((r) => r.wave === id)
          .sort((a, b) => (zoneOrder.get(a.zone) ?? 99) - (zoneOrder.get(b.zone) ?? 99) || a.id.localeCompare(b.id));
        const lo = rows.reduce((s, r) => s + num(r.usd_low), 0);
        const hi = rows.reduce((s, r) => s + num(r.usd_high), 0);
        return { id, name: w?.name ?? id, what: w?.what ?? '', rows, lo, hi };
      })
      .filter((g) => g.rows.length);
  });

  const counts = $derived(Object.fromEntries(FATES.map((f) => [f, all.filter((r) => r.fate === f).length])));
  const total = $derived({
    lo: shown.reduce((s, r) => s + num(r.usd_low), 0),
    hi: shown.reduce((s, r) => s + num(r.usd_high), 0),
  });

  /** A ruling cell names a decision (D-123, or "04-luxury D-835"), a block or a row: the decision opens. */
  const decisionIn = (s: string) => s.match(/\bD-\d+\b/)?.[0] ?? '';
</script>

{#if !dream}
  <p class="muted">This project keeps no dream table.</p>
{:else}
  <div class="tools">
    <label class="find"><Search size={15} /><input bind:value={q} placeholder="Filter {all.length} rows" aria-label="Filter the dream" /></label>
    <div class="fates" role="group" aria-label="Fate">
      <button class="chip" class:on={!only} onclick={() => (only = '')}>all {all.length}</button>
      {#each FATES as f (f)}
        {#if counts[f]}
          <button class="chip fate {f}" class:on={only === f} onclick={() => (only = only === f ? '' : f)}>{FATE_LABEL[f]} {counts[f]}</button>
        {/if}
      {/each}
    </div>
    <span class="faint">{shown.length} shown{#if money(total.lo, total.hi)} · {money(total.lo, total.hi)} as estimated{/if}</span>
  </div>

  {#each groups as g (g.id)}
    <section class="wave">
      <header>
        <span class="id">{g.id}</span>
        <h2>{g.name}</h2>
        <span class="faint">{g.rows.length} rows{#if money(g.lo, g.hi)} · {money(g.lo, g.hi)}{/if}</span>
      </header>
      {#if g.what}<p class="what">{g.what}</p>{/if}
      <ul>
        {#each g.rows as r (r.id)}
          <li>
            <button class="card" onclick={() => router.go({ name: 'row', area, table: 'dream', key: r.id })}>
              <span class="top">
                <span class="id">{r.id}</span>
                <strong>{r.item}</strong>
                <span class="chip fate {r.fate}">{FATE_LABEL[r.fate] ?? r.fate}</span>
                {#if r.zone}<span class="chip quiet">{zoneName.get(r.zone) ?? r.zone}</span>{/if}
                {#if money(num(r.usd_low), num(r.usd_high))}<span class="cost">{money(num(r.usd_low), num(r.usd_high))}</span>{/if}
              </span>
              <span class="body">{r.dream}</span>
              {#if r.leaves_ready}<span class="ready"><b>Earlier waves leave ready:</b> {r.leaves_ready}</span>{/if}
            </button>
            {#if r.ruled}
              <span class="ruled">
                {#if decisionIn(r.ruled)}
                  <a href={`#/d/${encodeURIComponent(decisionIn(r.ruled))}`}>{r.ruled}</a>
                {:else}{r.ruled}{/if}
              </span>
            {/if}
          </li>
        {/each}
      </ul>
    </section>
  {/each}
{/if}

<style>
  .tools {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 18px;
    font-size: 13px;
    flex-wrap: wrap;
  }
  .find {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 0 12px;
    height: 36px;
    width: 260px;
    border-radius: var(--r-2);
    border: 1px solid var(--line);
    background: var(--bg-raise);
    color: var(--text-3);
  }
  .find input {
    flex: 1;
    background: none;
    border: 0;
    outline: 0;
    color: var(--text);
  }
  .fates {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
  }
  .fates .chip {
    cursor: pointer;
  }
  .fates .chip.on {
    outline: 2px solid var(--sky);
    outline-offset: 1px;
  }
  .fate.keep {
    color: var(--text-2);
  }
  .fate.remove {
    background: var(--accent-soft);
    color: var(--accent-2);
    border-color: var(--accent-line);
  }
  .fate.replace {
    background: var(--cool-soft);
    color: var(--sky);
  }
  .fate.add {
    background: var(--steel);
    color: var(--foam);
    border-color: transparent;
  }
  .fate.option {
    background: transparent;
    color: var(--accent-2);
    border: 1px dashed var(--accent-line);
  }
  .fate.avoid {
    background: transparent;
    color: var(--text-4);
    text-decoration: line-through;
  }
  .wave {
    margin-bottom: 28px;
  }
  .wave header {
    display: flex;
    align-items: baseline;
    gap: 10px;
    flex-wrap: wrap;
  }
  .wave h2 {
    margin: 0;
    font-size: 18px;
  }
  .what {
    margin: 6px 0 12px;
    color: var(--text-3);
    font-size: 13px;
    max-width: 90ch;
  }
  ul {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  li {
    border: 1px solid var(--line-soft);
    border-radius: var(--r-2);
    background: var(--surface);
  }
  .card {
    width: 100%;
    text-align: left;
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 12px 14px 8px;
    background: none;
    border: 0;
    color: var(--text);
    cursor: pointer;
  }
  .top {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 6px 10px;
  }
  .cost {
    margin-left: auto;
    font-variant-numeric: tabular-nums;
    color: var(--text-2);
    font-size: 13px;
  }
  .body {
    font-size: 14px;
    color: var(--text-2);
    line-height: 1.45;
  }
  .ready {
    font-size: 12.5px;
    color: var(--text-3);
  }
  .ready b {
    font-weight: 560;
    color: var(--text-3);
  }
  .ruled {
    display: block;
    padding: 0 14px 10px;
    font-size: 12px;
    color: var(--text-4);
  }
  .ruled a {
    color: var(--sky);
  }
  @media (max-width: 759px) {
    .find {
      width: 100%;
    }
    .cost {
      margin-left: 0;
      flex-basis: 100%;
    }
  }
</style>
