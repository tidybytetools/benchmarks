"""Runs one tool over a list of inputs in a fresh process and records timing and peak memory.
Usage: python -m bench.worker SECTION TOOL ITEMS.json OUT.json SPAWN_TS"""
import sys, time, json, resource, os
def peak_mb():
    # VmHWM = this process's own peak resident memory (ru_maxrss can carry the parent's value across fork)
    try:
        for line in open('/proc/self/status'):
            if line.startswith('VmHWM:'): return int(line.split()[1]) / 1024
    except OSError: pass
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
def main():
    section, tool, items_path, out_path, spawn_ts = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])
    t_boot = time.time() - spawn_ts
    items = json.load(open(items_path, encoding='utf-8'))
    from bench.adapters import ADAPTERS
    t0 = time.perf_counter(); res = {'boot_s': t_boot}
    try:
        run = ADAPTERS[section][tool]()
    except Exception as e:
        msg = str(e)
        res.update({'setup_error': msg[:500], 'not_run': msg.startswith('NOT_RUN')})
        json.dump(res, open(out_path, 'w')); return
    res['import_s'] = time.perf_counter() - t0
    outs = []
    for i, it in enumerate(items):
        t1 = time.perf_counter()
        try:
            o = run(it); outs.append({'ok': True, 'out': o, 'sec': time.perf_counter() - t1})
        except Exception as e:
            outs.append({'ok': False, 'err': (type(e).__name__ + ': ' + str(e))[:300], 'sec': time.perf_counter() - t1})
        if i == 0: res['first_done_s'] = time.time() - spawn_ts   # cold start: process spawn -> first result
    res['items'] = outs
    res['total_s'] = time.perf_counter() - t0
    res['peak_rss_mb'] = peak_mb()
    json.dump(res, open(out_path, 'w'), default=str, ensure_ascii=False)
if __name__ == '__main__':
    main()
