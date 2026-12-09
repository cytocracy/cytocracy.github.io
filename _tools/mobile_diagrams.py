import re, sys
class D:
    def __init__(s, mid): s.mid, s.o = mid, []
    def box(s, x, y, w, h, title, subs=(), cls='', subcls=None, ls=18, wrap=False):
        s.o.append(f'<rect class="bx{(" "+cls) if cls else ""}" x="{x}" y="{y}" width="{w}" height="{h}"/>')
        n = len(subs); ty = y + h/2 - n*ls/2 + 5
        s.o.append(f'<text class="t" x="{x+14}" y="{ty:.1f}">{title}</text>')
        for i, t in enumerate(subs):
            c = (subcls if subcls is not None else cls) if (i == 0 or wrap) else ''
            s.o.append(f'<text class="s{(" "+c) if c else ""}" x="{x+14}" y="{ty+ls*(i+1):.1f}">{t}</text>')
    def w(s, pts, cls='', end=True, start=False):
        p = ' '.join(f'{a},{b}' for a, b in pts)
        m = (f' marker-start="url(#{s.mid})"' if start else '') + (f' marker-end="url(#{s.mid})"' if end else '')
        s.o.append(f'<polyline class="w{(" "+cls) if cls else ""}" points="{p}"{m}/>')
    def t(s, x, y, txt, cls='s', anchor='start'):
        s.o.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{txt}</text>')
    def rg(s, x, y, w, h): s.o.append(f'<rect class="rg" x="{x}" y="{y}" width="{w}" height="{h}"/>')
    def path(s, d, cls='rg'): s.o.append(f'<path class="{cls}" d="{d}"/>')
    def svg(s, vb, label, extra=''):
        return (f'<svg class="m{extra}" viewBox="{vb}" role="img" aria-label="{label}"><defs><marker id="{s.mid}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="ah" d="M0,0 L8,4 L0,8 z"/></marker></defs>'
                + ''.join(s.o) + '</svg>')

out = {}

# 1. protocol system
d = D('ah-proto-m')
names = ['Pressure transducer board', 'Load cell board', 'RTD board', 'Thermocouple board', 'Actuator board']
for i, n in enumerate(names):
    y = i*56
    d.box(24, y, 262, 48, n, ['ESP32-S3 · daq-protocol'], 'hl')
    d.w([(286, y+24), (312, y+24)], end=False)
    d.w([(8, y+24), (24, y+24)], 'dash', end=False)
d.w([(8, 24), (8, 248)], 'dash', end=False)
d.w([(312, 24), (312, 326)])
d.t(8, 290, 'board ↔ board: NO_CONNECTION_ABORT')
d.t(8, 307, 'when the server link drops')
d.box(24, 326, 312, 46, 'Ethernet switch', ['UDP'], ls=16)
d.w([(70, 372), (70, 428)]); d.t(82, 395, 'sensor data · heartbeats')
d.w([(290, 428), (290, 372)]); d.t(278, 413, 'config · commands · abort', anchor='end')
d.box(24, 428, 312, 70, 'DAQ server', ['C++ · links daq-protocol', 'state machine · logging · console'], 'hl', ls=16)
out['ah-proto'] = d.svg('-4 -4 348 508', 'Boards and DAQ server sharing one protocol library over UDP')

# 2. state machine
d = D('ah-sm-m')
L, R, CW = 0, 200, 170
rc = R + CW/2
box = lambda x, y, t, s, c='': d.box(x, y, CW, 52, t, [s], c, ls=17)
box(R, 0, 'Waiting for server', 'SETUP')
d.w([(rc, 52), (rc, 100)]); d.t(rc-8, 81, 'config', anchor='end')
box(R, 100, 'Active', 'streaming · commands', 'ok')
d.w([(225, 152), (225, 200)]); d.t(215, 181, 'no heartbeat 5 s', anchor='end')
d.w([(345, 200), (345, 152)]); d.t(285, 181, 'heartbeat', anchor='middle')
box(R, 200, 'Connection loss', 'server silent', 'warn')
d.w([(rc, 252), (rc, 300)]); d.t(rc-8, 273, '10 s ·', anchor='end'); d.t(rc-8, 288, 'controller', anchor='end')
d.w([(R, 226), (85, 226), (85, 300)]); d.t(95, 258, '10 s ·'); d.t(95, 273, 'other boards')
box(L, 300, 'Follower', 'obey the controller', 'bad')
box(R, 300, 'No-connection abort', 'vent all · ping PTs', 'bad')
d.w([(rc, 352), (rc, 410)]); d.t(rc+8, 377, 'PTs'); d.t(rc+8, 392, 'reporting')
d.w([(R, 340), (185, 340), (185, 436), (CW, 436)]); d.t(177, 372, 'no PT data', anchor='end'); d.t(177, 387, 'after 2 s', anchor='end')
box(L, 410, 'No-PT abort', 'vent, then wait', 'bad')
box(R, 410, 'PT abort', 'wait for pressure drop', 'bad')
d.w([(85, 462), (85, 546), (110, 546)]); d.t(95, 492, '10 s')
d.w([(rc, 462), (rc, 546), (260, 546)]); d.t(rc-8, 492, 'pressure low', anchor='end'); d.t(rc-8, 507, 'or 10 s', anchor='end')
d.box(110, 520, 150, 52, 'Abort finished', ['closed · ABORT_DONE'], 'bad', ls=17)
d.w([(185, 572), (185, 596), (386, 596), (386, 126), (370, 126)]); d.t(285, 614, 'CLEAR_ABORT → Active', anchor='middle')
out['ah-sm'] = d.svg('-4 -4 396 626', 'Board state machine: waiting for server, active, connection loss, and the abort sequence', ' sm2')

# 3. two tasks
d = D('ah-rtos-m')
d.box(0, 0, 150, 56, 'DAQ server', ['UDP'])
d.box(190, 0, 160, 56, 'W5500', ['Ethernet · SPI'])
d.w([(150, 28), (190, 28)], start=True)
d.w([(270, 56), (270, 122)], start=True)
d.rg(-8, 106, 366, 112); d.t(-8, 98, 'Core 0', 'lb')
d.box(10, 122, 330, 80, 'Network task', ['every packet, every 1 ms', 'heartbeats · sends · OTA gate'], 'hl')
d.w([(70, 324), (70, 202)], 'hl'); d.t(82, 256, 'chunks', 's hl'); d.t(82, 272, 'drop-oldest queue')
d.w([(250, 202), (250, 324)], 'hl'); d.t(262, 256, 'commands', 's hl'); d.t(262, 272, 'config', 's'); d.t(262, 288, 'queue')
d.rg(-8, 308, 366, 112); d.t(-8, 300, 'Core 1', 'lb')
d.box(10, 324, 330, 80, 'ADC task', ['DRDY timeout · re-init', 'batches chunks'], 'hl')
d.box(0, 470, 160, 56, 'ADS1262 ADC', ['SPI · data ready'])
d.w([(60, 470), (60, 404)])
d.box(190, 470, 170, 56, 'Task watchdog', ['5 s · reboot if hung'], 'warn')
d.w([(340, 162), (372, 162), (372, 446), (300, 446), (300, 470)], 'dash')
d.w([(340, 364), (372, 364)], 'dash', end=False)
out['ah-rtos'] = d.svg('-12 -4 392 536', 'Two FreeRTOS tasks pinned to separate cores, joined by queues, both watched by the task watchdog')

# 4. video
d = D('ah-video-m')
L, R, CW = 0, 200, 170
d.box(L, 0, CW, 56, 'HDMI camera', ['source'])
d.box(R, 0, CW, 56, 'HV-320', ['H.264 → DVB-T'])
d.w([(CW, 28), (R, 28)])
d.w([(285, 56), (285, 120)]); d.t(277, 84, '1280 MHz', anchor='end'); d.t(277, 100, 'over the air', anchor='end')
d.box(R, 120, CW, 56, 'UT-130', ['USB receiver'])
d.t(188, 144, 'vendor software:', anchor='end'); d.t(188, 160, 'Windows only', anchor='end')
d.w([(285, 176), (285, 200), (85, 200), (85, 250)])
d.rg(-12, 216, 394, 492); d.t(370, 236, 'User space', 'lb', 'end')
d.box(L, 250, CW, 76, 'libusb driver', ['hides_rx.c ·', 'tuning · mixer'], 'hl', wrap=True)
d.box(R, 250, CW, 76, 'TS demux', ['Swift · align', '+ demux'], 'hl', wrap=True)
d.w([(CW, 288), (R, 288)])
d.w([(40, 326), (40, 400)], start=True); d.t(52, 348, 'status 1/s'); d.t(52, 364, 'retune · restart'); d.t(52, 380, '· reopen')
d.box(L, 400, CW, 60, 'LinkMonitor', ['classify · recover'], 'hl')
d.w([(285, 326), (285, 400)])
d.box(R, 400, CW, 76, 'VideoToolbox', ['decode,', 'frame-as-ready'], 'hl', wrap=True)
d.w([(285, 476), (285, 530)])
d.box(R, 530, CW, 60, 'Viewer', ['DAQ console · live'])
d.w([(R, 312), (185, 312), (185, 650), (CW, 650)])
d.w([(185, 560), (CW, 560)])
d.box(L, 520, CW, 76, 'UDP out', ['OBS · VLC ·', 'ffmpeg'])
d.box(L, 620, CW, 60, 'AudioQueue', ['audio'])
out['ah-video'] = d.svg('-16 -4 402 716', 'Live video pipeline from camera to the DAQ console')

# 5. dmx
d = D('ah-dmx-m')
L, R, CW, A = 0, 200, 170, 130
rows = [0, 100, 200, 300, 400, 500]
d.rg(-10, 186, 190, 180); d.t(-10, 178, 'Host-tested', 'lb hl')
chain = [('Ethernet', 'hw/eth · MAC', ''), ('lwIP', 'net · UDP multicast', ''), ('sACN parser', 'logic/sacn', 'hl'),
         ('Merge', 'priority · HTP · hold', 'hl'), ('DMX driver', 'hw/dmx · break, MAB', ''), ('XLR A / B', '2 universes', '')]
for y, (t, s_, c) in zip(rows, chain): d.box(L, y, CW, 52, t, [s_], c)
for y in rows[:-1]: d.w([(A, y+52), (A, y+100)])
d.box(R, 0, CW, 52, 'DIP switches', ['hw/dip'])
d.w([(285, 52), (285, 100)])
d.box(R, 100, CW, 52, 'Debounce', ['logic/debounce'], 'hl')
d.w([(R, 126), (CW, 126)]); d.t(R, 176, 'universe →'); d.t(R, 192, 'join group')
d.box(R, 300, CW, 52, 'Status LEDs', ['logic/status'], 'hl')
d.w([(CW, 326), (R, 326)]); d.t(R, 290, 'source count')
d.box(R, 400, CW, 52, 'Watchdog', ['hw/fault · trap dump'])
out['ah-dmx'] = d.svg('-14 -4 388 560', 'DMX node firmware layers from Ethernet to the XLR outputs')

# 6. eos
d = D('ah-eos-m')
L, R, CW = 0, 200, 170
d.path('M-12,20 H382 V296 H188 V512 H-12 Z'); d.t(-12, 10, 'Eos process', 'lb')
d.box(L, 36, CW, 56, 'Show model', ['cues · subs · live'])
d.box(R, 36, CW, 56, 'Frame dispatch', ['levels per slot'])
d.w([(CW, 64), (R, 64)])
d.w([(285, 92), (285, 146)]); d.w([(285, 119), (85, 119), (85, 146)])
d.box(L, 146, CW, 56, 'Normal level path', ['real level changes'], 'hl')
d.box(R, 146, CW, 56, 'Flash injector', ['watermark · ~60 s'], 'bad')
d.w([(85, 202), (85, 256)]); d.w([(285, 202), (285, 229), (85, 229)], end=False)
d.box(L, 256, CW, 56, 'Slot writer', ['one shared store'], 'hl')
d.box(R, 230, CW, 56, 'Universe buffer', ['512 bytes · ~44 Hz'])
d.w([(CW, 284), (185, 284), (185, 258), (R, 258)])
d.w([(285, 286), (285, 340)])
d.box(R, 340, CW, 56, 'Network', ['skipped offline'])
d.w([(85, 312), (85, 360)], 'hl'); d.t(95, 341, 'inline hook', 's hl')
d.box(L, 360, CW, 56, 'Read caller', ['return address'], 'hl')
d.w([(85, 416), (85, 448)], 'hl')
d.box(L, 448, CW, 56, 'Caller check', ['flash → drop'], 'hl')
d.w([(CW, 476), (R, 476)], 'hl')
d.box(R, 448, CW, 56, 'Live log', ['print on change'])
out['ah-eos'] = d.svg('-16 -4 402 522', 'Two routines write the DMX buffer through one shared store; the tap hooks that store and drops writes whose caller is the flash injector')

# 7. gradescope
d = D('ah-gs-m')
d.box(0, 0, 140, 56, 'Setup page', ['one-time setup'])
d.box(160, 0, 140, 56, 'cron-job.org', ['every 30 min'])
steps = [('GitHub Actions', "in each user's copy", ''), ('gradescope.py', 'log in · scrape assignments', ''),
         ('calendar_sync.py', 'upsert by gradescope_id', 'hl'), ('Google Calendar', '⬜ Due → ✅ Submitted', '')]
for i, (t, s_, c) in enumerate(steps):
    y = 92 + i*92
    d.box(0, y, 300, 56, t, [s_], c)
    if i: d.w([(40, y-36), (40, y)])
d.w([(70, 56), (70, 92)]); d.w([(230, 56), (230, 92)])
d.t(0, 454, 're-runs update events in place,', 's hl'); d.t(0, 470, 'never duplicate', 's hl')
out['ah-gs'] = d.svg('-4 -4 308 482', "The setup page and a cron-job.org timer both feed GitHub Actions in each user's copy, which scrapes Gradescope and updates Google Calendar")

html = open(sys.argv[1]).read()
html = re.sub(r'\n[ \t]*<svg class="m[ "][^\n]*?</svg>', '', html)  # idempotent: drop old mobile svgs
for mid, svg in out.items():
    i = html.index(f'id="{mid}"'); j = html.index('</svg>', i) + 6
    html = html[:j] + '\n    ' + svg + html[j:].lstrip(' \t')
open(sys.argv[1], 'w').write(html)
