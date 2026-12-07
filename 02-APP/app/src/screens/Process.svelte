<!--
  The Process (01-PROCESS, D-878): every task of every project in one working order, wave by
  wave, from the car as it stands to the finished car. The strip names each wave's outcome and
  how far it has got; the list under it is every project's TODO at once, each row with its
  project named. A project's TODO tab is the same list filtered to its rows.
  Reads (R6): 01-PROCESS work and waves, through app.svelte.ts.
-->
<script lang="ts">
  import Progress from '../components/Progress.svelte';
  import { app, PROCESS } from '../lib/app.svelte';
  import { href } from '../lib/router.svelte';
  import Todo from './project/Todo.svelte';

  let { id }: { id?: string } = $props();

  const all = $derived(app.work(PROCESS));
  const waves = $derived(
    app.waves.map((w) => {
      const rows = all.filter((r) => r.wave === w.id && r.status !== 'dropped');
      const done = rows.filter((r) => r.status === 'done').length;
      const ready = rows.filter((r) => r.status === 'ready').length;
      const yours = rows.filter((r) => r.status === 'ready' && r.owner === 'camden').length;
      const projects = [...new Set(rows.filter((r) => r.status !== 'done').map((r) => r.project))];
      return { ...w, total: rows.length, done, open: rows.length - done, ready, yours, projects };
    }),
  );
  /** The wave the car is in: the first wave in the order with anything open (the tools lane runs beside them). */
  const now = $derived(waves.find((w) => w.id !== 'TL' && w.open > 0)?.id ?? '');
  const name = (p: string) => app.area(p)?.project.title || p;
  /** His questions about the order of the work itself (PRO blocks, D-879). */
  const blocks = $derived(app.blocks(PROCESS).filter((b) => !app.answer(PROCESS, b.id)));

  function jump(wid: string) {
    document.getElementById(`wave-${wid}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
</script>

<div class="page">
  {#if id}
    <Todo area={PROCESS} {id} />
  {:else}
    <header class="head">
      <p class="label">Process</p>
      <h1>From the car as it stands to the finished car</h1>
      <p class="muted lede">
        Every task of every project in one order. The projects hold what the car will be; this holds how it gets there,
        each task once. A wave ends in an outcome, and nothing in it waits on a later one.
      </p>
    </header>

    {#if blocks.length}
      <section class="asks">
        <h2>Waiting for you here</h2>
        <ul>
          {#each blocks as b (b.id)}
            <li><a href={href({ name: 'blocks', area: PROCESS, id: b.id })}><span class="mono">{b.id}</span> {b.title}</a></li>
          {/each}
        </ul>
      </section>
    {/if}

    <ol class="waves">
      {#each waves as w (w.id)}
        <li class:now={w.id === now} class:closed={w.total > 0 && w.open === 0} class:lane={w.id === 'TL'}>
          <button class="hit" onclick={() => jump(w.id)} aria-label="Go to {w.id} {w.name} in the list"></button>
          <p class="top">
            <span class="wid mono">{w.id}</span>
            <strong>{w.name}</strong>
            {#if w.id === now}<span class="chip accent">now</span>{/if}
          </p>
          <p class="what">{w.what}</p>
          {#if w.total}
            <Progress done={w.done} total={w.total} />
            <p class="meta faint">
              {`${w.ready} can start${w.yours ? ` · ${w.yours} yours` : ''}`}
              {#if w.projects.length}<br />{w.projects.map(name).join(' · ')}{/if}
            </p>
          {:else}
            <p class="meta faint">No rows yet - planned when the waves before it are.</p>
          {/if}
          <p class="when"><span class="faint">Done when:</span>&nbsp;{w.done_when}</p>
        </li>
      {/each}
    </ol>

    <Todo area={PROCESS} />
  {/if}
</div>

<style>
  .head {
    margin: 12px 0 20px;
  }
  h1 {
    font-size: clamp(26px, 3vw, 34px);
    margin-top: 6px;
  }
  .lede {
    max-width: 72ch;
    margin-top: 8px;
  }
  .asks {
    margin: 0 0 22px;
    padding: 14px 16px;
    border-radius: var(--r-2);
    border: 1px solid var(--accent-line);
    background: var(--accent-soft);
  }
  .asks h2 {
    margin: 0 0 8px;
    font-size: 15px;
  }
  .asks ul {
    margin: 0;
    padding: 0;
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-size: 14px;
  }
  .waves {
    list-style: none;
    margin: 0 0 28px;
    padding: 0;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
    gap: 12px;
  }
  .waves li {
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 14px 16px;
    border-radius: var(--r-2);
    border: 1px solid var(--line-soft);
    background: var(--surface);
  }
  .waves li.now {
    border-color: var(--accent-line);
    box-shadow: var(--shadow-1);
  }
  .waves li.closed {
    opacity: 0.7;
  }
  .waves li.lane {
    border-style: dashed;
  }
  .hit {
    position: absolute;
    inset: 0;
    background: none;
    border: 0;
    cursor: pointer;
    border-radius: inherit;
  }
  .top {
    display: flex;
    align-items: baseline;
    gap: 8px;
    margin: 0;
  }
  .wid {
    color: var(--text-3);
    font-size: 12.5px;
  }
  .what {
    margin: 0;
    font-size: 13px;
    color: var(--text-2);
    line-height: 1.45;
  }
  .meta,
  .when {
    margin: 0;
    font-size: 12px;
    line-height: 1.45;
  }
  .when {
    color: var(--text-3);
  }
</style>
