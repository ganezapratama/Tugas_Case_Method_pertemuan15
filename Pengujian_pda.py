
import itertools
import time
from itertools import islice

from automata.pda.npda import NPDA
from automata.pda.dpda import DPDA


# ============================================================
# 1. DEFINISI ALFABET DAN SIMBOL STACK
# ============================================================

KODE = {
    'd': 'd',
    'p': 'p',
    'b': 'b',
    '/d': 'D',
    '/p': 'P',
    '/b': 'B'
}

enc = lambda tok: ''.join(KODE[t] for t in tok.split())

OPEN = {
    'd': 'D',
    'p': 'P',
    'b': 'B'
}

CLOSE = {
    'D': 'D',
    'P': 'P',
    'B': 'B'
}

G = {'Z', 'D', 'P', 'B'}


# ============================================================
# 2. MEMBANGUN NONDETERMINISTIC PDA (NPDA)
# ============================================================

def build_npda():

    transitions = {
        'q0': {},
        'qf': {}
    }

    # Transisi membuka pasangan:
    # d -> D, p -> P, b -> B
    # Simbol pembuka dimasukkan ke stack.

    for a, X in OPEN.items():

        transitions['q0'][a] = {}

        for top in G:

            transitions['q0'][a][top] = {
                ('q0', (X, top))
            }

    # Transisi menutup pasangan:
    # Hanya boleh menutup simbol yang sesuai.

    for a, X in CLOSE.items():

        transitions['q0'][a] = {
            X: {('q0', '')}
        }

    # Transisi epsilon:
    # Jika stack hanya berisi Z, NPDA dapat
    # berpindah ke state akhir.

    transitions['q0'][''] = {
        'Z': {('qf', ('Z',))}
    }

    return NPDA(
        states={'q0', 'qf'},
        input_symbols=set(OPEN) | set(CLOSE),
        stack_symbols=G,
        transitions=transitions,
        initial_state='q0',
        initial_stack_symbol='Z',
        final_states={'qf'},
        acceptance_mode='final_state'
    )


# ============================================================
# 3. MEMBANGUN DETERMINISTIC PDA (DPDA)
# ============================================================

def build_dpda():

    # DPDA menggunakan penanda akhir input '$'.

    t = {
        'q0': {}
    }

    # Transisi membuka pasangan.

    for a, X in OPEN.items():

        t['q0'][a] = {
            top: ('q0', (X, top))
            for top in G
        }

    # Transisi menutup pasangan.

    for a, X in CLOSE.items():

        t['q0'][a] = {
            X: ('q0', '')
        }

    # Transisi akhir ketika stack kembali ke Z.

    t['q0']['$'] = {
        'Z': ('qf', ('Z',))
    }

    return DPDA(
        states={'q0', 'qf'},
        input_symbols=set(OPEN) | set(CLOSE) | {'$'},
        stack_symbols=G,
        transitions=t,
        initial_state='q0',
        initial_stack_symbol='Z',
        final_states={'qf'},
        acceptance_mode='final_state'
    )


# ============================================================
# 4. ORACLE / DEFINISI BAHASA DYCK TIGA JENIS PASANGAN
# ============================================================

def oracle(s):

    st = []

    for c in s:

        if c in OPEN:

            st.append(c)

        elif not st or st.pop().upper() != c:

            return False

    return not st


# Membuat kedua mesin.

npda = build_npda()
dpda = build_dpda()


# ============================================================
# 5. PENGUJIAN M ASLI JIKA DIBUAT SEBAGAI DPDA
# ============================================================

print("\n=== 1. PENGUJIAN NONDETERMINISM ===")

try:

    transitions_test = {
        'q0': {
            '': {
                'Z': ('qf', ('Z',))
            }
        }
    }

    # Transisi pembuka pada Z juga tersedia.
    # Ini bertabrakan dengan transisi epsilon.

    for a, X in OPEN.items():

        transitions_test['q0'][a] = {
            'Z': ('q0', (X, 'Z'))
        }

    test_dpda = DPDA(
        states={'q0', 'qf'},
        input_symbols=set(OPEN) | set(CLOSE),
        stack_symbols=G,
        transitions=transitions_test,
        initial_state='q0',
        initial_stack_symbol='Z',
        final_states={'qf'},
        acceptance_mode='final_state'
    )

    print("DPDA berhasil dibuat.")

except Exception as e:

    print("Jenis error:", type(e).__name__)
    print("Keterangan:", e)


# ============================================================
# 6. TRANSITION COVERAGE
# ============================================================

print("\n=== 2. TRANSITION COVERAGE ===")


def cakupan(suite):

    used = set()

    for tok in suite:

        prev = None

        try:

            for c in dpda.read_input_stepwise(enc(tok) + '$'):

                if prev is not None and prev.remaining_input:

                    used.add((
                        prev.state,
                        prev.remaining_input[0],
                        prev.stack.top()
                    ))

                prev = c

        except Exception:

            pass

    return len(used), used


# Suite dibuat untuk mencakup seluruh kombinasi
# simbol pembuka dan kondisi stack.

suite = ['']

prefix = {
    'Z': [],
    'D': ['d'],
    'P': ['p'],
    'B': ['b']
}

for top, awal in prefix.items():

    for a in OPEN:

        tutup = ['/' + a]

        # Menutup kembali simbol yang sebelumnya dibuka.
        tutup += ['/' + x for x in reversed(awal)]

        tokens = awal + [a] + tutup

        suite.append(' '.join(tokens))


jumlah, transisi = cakupan(suite)

print("Jumlah transisi tercakup:", jumlah)
print("Daftar transisi yang tercakup:")

for item in sorted(transisi):

    print(item)


# ============================================================
# 7. PENGUJIAN EKSAUSTIF PANJANG 0 SAMPAI 7
# ============================================================

print("\n=== 3. PENGUJIAN EKSAUSTIF ===")

salah = 0
total = 0

for n in range(8):

    for tup in itertools.product('dpbDPB', repeat=n):

        s = ''.join(tup)

        hasil_oracle = oracle(s)

        hasil_npda = npda.accepts_input(s)

        hasil_dpda = dpda.accepts_input(s + '$')

        total += 1

        if hasil_npda != hasil_oracle:

            salah += 1

        if hasil_dpda != hasil_oracle:

            salah += 1


print("Jumlah string diuji:", total)
print("Jumlah perbandingan:", total * 2)
print("Jumlah hasil salah:", salah)


# ============================================================
# 8. PERTUMBUHAN JUMLAH LANGKAH DAN WAKTU EKSEKUSI
# ============================================================

print("\n=== 4. PERTUMBUHAN LANGKAH DAN WAKTU ===")

for n in [1000, 2000, 4000, 8000, 16000]:

    input_test = 'd' * n + 'D' * n + '$'

    t0 = time.perf_counter()

    k = sum(
        1
        for _ in dpda.read_input_stepwise(input_test)
    )

    waktu = time.perf_counter() - t0

    print(
        "n =", n,
        "| langkah =", k,
        "| waktu =", round(waktu, 3), "detik"
    )


# ============================================================
# 9. NPDA DENGAN SIKLUS EPSILON
# ============================================================

print("\n=== 5. PENGUJIAN SIKLUS EPSILON ===")

loop = NPDA(

    states={'q0', 'qf'},

    input_symbols={'a'},

    stack_symbols={'Z', 'A'},

    transitions={

        'q0': {

            '': {

                'Z': {
                    ('q0', ('A', 'Z'))
                },

                'A': {
                    ('q0', ('A', 'A'))
                }

            }

        }

    },

    initial_state='q0',

    initial_stack_symbol='Z',

    final_states={'qf'},

    acceptance_mode='final_state'
)


# Mengambil maksimal 2000 konfigurasi.
# Siklus epsilon terus menambah simbol A pada stack.

langkah = list(
    islice(
        loop.read_input_stepwise('a'),
        2000
    )
)

print("Jumlah konfigurasi:", len(langkah))

print(
    "Panjang stack pada konfigurasi terakhir:",
    len(next(iter(langkah[-1])).stack)
)

print("NPDA masih berjalan melalui siklus epsilon.")
