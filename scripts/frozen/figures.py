"""Figures for the paper, drawn from the results files (run key_features.py and dimensions.py first).

Writes PNG (300 dpi, for the paper) and SVG to "key feature results/figures/":
  fig1_chapter_features   Anthropic articles vs each comparison corpus on Batchelor & Smith's 22 features
  fig2_replication        the chapter's d values against this study's MAT replication (SPR vs MICUSP)
  fig3_dimensions         Biber's Dimension 1 (involved vs informational) and 4 (overt persuasion), every
                          text in all six corpora
  fig4_paired             each article against its own research paper on Dimensions 1 and 4
  fig5_peer_lab           Anthropic against press releases and against Google DeepMind, 18 features
  fig6_years              team means in 2024-25 and 2025-26 on Dimensions 1 and 2

Colours follow the corpus in every figure (validated categorical palette, light surface): Anthropic blue,
press releases orange, student reports aqua, research papers yellow, DeepMind magenta; the earlier
Anthropic year is a lighter step of Anthropic's blue with hollow markers. Each corpus also has its own
marker shape and is labelled directly, so colour is never the only cue (the lighter hues are below 3:1
contrast on white). Values for every point are in the CSV files beside the figures. Intervals are 95%
bootstrap intervals (Anthropic corpora resampled by team, then article).
Run:  python figures.py
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'key feature results')
OUT = os.path.join(RES, 'figures')
os.makedirs(OUT, exist_ok=True)

INK, INK2, GRID, SURFACE = '#1f1f1f', '#6b6b6b', '#e6e6e6', '#ffffff'
# categorical slots 1-5 of the validated palette, fixed per corpus; the earlier Anthropic year is the same
# entity, so it takes a lighter step of Anthropic's blue (ordinal step 250) and a hollow marker
C = {'Anthropic': '#257de0', 'SPR': '#f47230', 'MICUSP': '#00b894', 'Papers': '#f2a600', 'DeepMind': '#ee7fac',
     'Anthropic 2024-25': '#84b9f3'}
NAME = {'Anthropic': 'Anthropic research articles', 'SPR': 'Science press releases', 'MICUSP': 'Student science reports (MICUSP)',
        'Papers': 'Research papers (paired)', 'DeepMind': 'Google DeepMind blog posts', 'Anthropic 2024-25': 'Anthropic articles, 2024-25'}
MARK = {'Anthropic': 'o', 'SPR': 'D', 'MICUSP': 's', 'Papers': '^', 'DeepMind': 'v', 'Anthropic 2024-25': 'o'}
LABEL = {'vb_public': 'Public verbs', 'nn_all': 'All nouns', 'nn_proper': 'Proper nouns', 'word_length': 'Word length',
         'vb_comm': 'Communication verbs', 'nn_common': 'Common nouns', 'vb_past': 'Past tense', 'tt_ratio': 'Lexical diversity (TTR)',
         'jj_time': 'Time adjectives', 'sub_conj_cond': 'Conditional clauses', 'jj_pred': 'Predicative adjectives',
         'vb_be': 'Be as main verb', 'all_def_art': 'Definite article', 'sub_conj_othr': 'Other subordinators',
         'vb_present': 'Present tense', 'passive_all': 'All passives', 'nn_place': 'Place nouns', 'mod_all': 'All modals',
         'conj_advl': 'Linking adverbials', 'passive_short': 'Short passives', 'mod_necess': 'Necessity modals',
         'mod_pred': 'Prediction modals'}
NOT_REPLICATED = {'nn_common', 'vb_present', 'tt_ratio'}   # near zero here; TTR = MAT's own since 2026-12-02

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'text.color': INK, 'axes.labelcolor': INK,
                     'xtick.color': INK2, 'ytick.color': INK, 'axes.edgecolor': GRID, 'axes.linewidth': 0.8,
                     'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'svg.fonttype': 'none'})


def tidy(ax, grid_axis='x'):
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.grid(axis=grid_axis, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def save(fig, name):
    for ext in ('png', 'svg'):
        fig.savefig(os.path.join(OUT, f'{name}.{ext}'), dpi=300, bbox_inches='tight')
    plt.close(fig)


ch = pd.read_csv(os.path.join(RES, 'chapter_features.csv'))
af = pd.read_csv(os.path.join(RES, 'all_features.csv')).set_index('feature')

# ---- Figure 1: the chapter's 22 features, Anthropic vs each comparison corpus ---------------------------
rows = ch[ch['MAT feature'].notna()].reset_index(drop=True)
y = np.arange(len(rows))[::-1]
fig, ax = plt.subplots(figsize=(7.2, 8.2))
ax.axvspan(-0.5, 0.5, color='#f4f4f4', zorder=0)
ax.axvline(0, color=INK2, lw=0.8, zorder=1)
series = [('SPR', 'd Anthropic vs SPR', -0.22), ('MICUSP', 'd Anthropic vs MICUSP', 0.0), ('Papers', 'd Anthropic vs Papers', 0.22)]
for corp, col, off in series:
    x = rows[col].astype(float).to_numpy()
    lo = af.loc[rows['MAT feature'], col + ' CI low'].to_numpy()
    hi = af.loc[rows['MAT feature'], col + ' CI high'].to_numpy()
    ax.hlines(y + off, lo, hi, color=C[corp], lw=1.2, zorder=2)
    ax.scatter(x, y + off, marker=MARK[corp], s=34, color=C[corp], edgecolor=SURFACE, linewidth=1, zorder=3,
               label=f'vs {NAME[corp][0].lower() + NAME[corp][1:]}')
labels = [LABEL.get(t, t) + (' †' if t in NOT_REPLICATED else '') for t in rows['their feature']]
ax.set_yticks(y, labels)
ax.set_ylim(-1.2, len(rows) - 0.4)
ax.set_xlabel("Cohen's d  (left: less frequent in Anthropic articles; right: more frequent)", color=INK2)
tidy(ax)
ax.text(0, -0.95, 'not key (|d| < 0.5)', ha='center', va='center', fontsize=7.5, color=INK2, bbox=dict(facecolor='#f4f4f4', edgecolor='none', pad=1.5), zorder=5)
ax.legend(loc='lower left', bbox_to_anchor=(-0.02, 1.0), ncol=3, frameon=False, fontsize=8, handletextpad=0.3, columnspacing=1.2)
ax.set_title("Anthropic articles on Batchelor & Smith's 22 key features", loc='left', fontsize=11, fontweight='bold', pad=26)
ax.text(0.0, -0.085, '† does not separate press releases from student reports under MAT (no replication). '
         'Bars: 95% bootstrap intervals. Features in the chapter\'s order (Figure 8.1).',
         fontsize=7.5, color=INK2, transform=ax.transAxes)
save(fig, 'fig1_chapter_features')

# ---- Figure 2: replication of the chapter (SPR vs MICUSP) ---------------------------------------------
fig, ax = plt.subplots(figsize=(4.8, 4.6))
xr, yr = ch['their d (SPR vs MICUSP)'].astype(float), ch['MAT d (SPR vs MICUSP)'].astype(float)
lim = (-1.6, 1.6)
ax.plot(lim, lim, color=GRID, lw=1.2, zorder=1)
ax.axhline(0, color=GRID, lw=0.8); ax.axvline(0, color=GRID, lw=0.8)
ax.scatter(xr, yr, s=36, color='#4a4a4a', edgecolor=SURFACE, linewidth=1, zorder=3)
for t, a, b in zip(ch['their feature'], xr, yr):
    if t in NOT_REPLICATED:
        ax.annotate(LABEL[t], (a, b), xytext={'tt_ratio': (6, 4), 'nn_common': (6, -11)}.get(t, (6, -3)),
                    textcoords='offset points', fontsize=7.5, color=INK2)
ax.set_xlim(lim); ax.set_ylim(lim)
ax.set_xlabel("Chapter's d (Biber Tagger, Figure 8.1)", color=INK2)
ax.set_ylabel("This study's d (MAT)", color=INK2)
r = np.corrcoef(xr, yr)[0, 1]
ax.set_title('Replication: press releases vs student reports', loc='left', fontsize=11, fontweight='bold')
ax.text(-1.5, 1.4, f'r = {r:.2f}; same direction for all 22 features', fontsize=8, color=INK2)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
ax.tick_params(length=0)
save(fig, 'fig2_replication')

# ---- Figure 3: Dimensions 1 and 4, every text --------------------------------------------------------
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']


def dims(pattern):
    import glob
    parts = []
    for f in glob.glob(os.path.join(HERE, pattern)):
        df = pd.read_csv(f)
        parts.append(df[df['Filename'] != os.path.basename(f)[len('Dimensions_'):-4]])
    return pd.concat(parts, ignore_index=True)


EARLIER = os.path.join(os.path.dirname(HERE), 'Anthropic corpus 2024-25')
D = {'Papers': dims('comparison/papers/txt/MAT_*/Statistics/Dimensions_*.csv'),
     'SPR': dims('comparison/eurekalert/MAT_*/Statistics/Dimensions_*.csv'),
     'DeepMind': dims('comparison/deepmind/txt/MAT_*/Statistics/Dimensions_*.csv'),
     'MICUSP': dims('comparison/micusp/MAT_*/Statistics/Dimensions_*.csv'),
     'Anthropic 2024-25': dims(os.path.join(EARLIER, 'txt', 'MAT_*', 'Statistics', 'Dimensions_*.csv')),
     'Anthropic': pd.concat([dims(f'txt/{t}/MAT_*/Statistics/Dimensions_*.csv').assign(team=t) for t in TEAMS], ignore_index=True)}
order = ['Papers', 'SPR', 'DeepMind', 'MICUSP', 'Anthropic 2024-25', 'Anthropic']
rng = np.random.default_rng(1)
fig, axes = plt.subplots(1, 2, figsize=(8.8, 5.0), sharey=True)
for ax, dim, title, left, right in [(axes[0], 'Dimension1', 'Dimension 1', 'more informational', 'more involved'),
                                    (axes[1], 'Dimension4', 'Dimension 4', 'less persuasive', 'more overtly persuasive')]:
    for i, c in enumerate(order):
        v = D[c][dim].to_numpy(float)
        jit = rng.uniform(-0.28, 0.28, len(v))
        if c == 'Anthropic 2024-25':     # hollow markers: same entity as Anthropic, earlier year
            ax.scatter(v, i + jit, s=12, facecolor='none', edgecolor='#2370cd', linewidth=0.8, alpha=0.7, zorder=2)
        else:
            ax.scatter(v, i + jit, s=6 if c == 'SPR' else 12, color=C[c], alpha=0.25 if c == 'SPR' else 0.55, linewidth=0, zorder=2)
        m = v.mean()
        ax.vlines(m, i - 0.38, i + 0.38, color=INK, lw=2, zorder=4)
        ax.text(m, i + 0.42, f'{m:.1f}', ha='center', va='bottom', fontsize=7.5, color=INK, zorder=5)
    ax.set_title(title, loc='left', fontsize=10, fontweight='bold')
    ax.set_xlabel(f'← {left}      {right} →', color=INK2)
    tidy(ax)
axes[0].set_yticks(range(len(order)), [f'{NAME[c]}\n(n = {len(D[c]):,})' for c in order])
axes[0].set_ylim(-0.6, len(order) - 0.2)
fig.suptitle("Biber's dimensions: every text, with corpus means", x=0.0, ha='left', fontsize=11, fontweight='bold', y=1.03)
save(fig, 'fig3_dimensions')

# ---- Figure 4: each article vs its own paper ------------------------------------------------------------
A, P = D['Anthropic'].set_index('Filename'), D['Papers'].set_index('Filename')
common = sorted(set(A.index) & set(P.index))
fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.2))
fig.subplots_adjust(wspace=0.35)
for ax, dim, title in [(axes[0], 'Dimension1', 'Dimension 1 (higher = more involved)'),
                       (axes[1], 'Dimension4', 'Dimension 4 (higher = more overtly persuasive)')]:
    p, a = P.loc[common, dim].to_numpy(float), A.loc[common, dim].to_numpy(float)
    for pi, ai in zip(p, a):
        ax.plot([0, 1], [pi, ai], color='#c9c9c9', lw=1, zorder=1)
    ax.scatter(np.zeros(len(p)), p, marker=MARK['Papers'], s=30, color=C['Papers'], edgecolor=SURFACE, lw=1, zorder=3)
    ax.scatter(np.ones(len(a)), a, marker=MARK['Anthropic'], s=30, color=C['Anthropic'], edgecolor=SURFACE, lw=1, zorder=3)
    ax.plot([0, 1], [p.mean(), a.mean()], color=INK, lw=2, zorder=4)
    ax.text(1.06, a.mean(), f'mean {a.mean():.1f}', va='center', fontsize=7.5)
    ax.text(-0.06, p.mean(), f'mean {p.mean():.1f}', va='center', ha='right', fontsize=7.5)
    ax.set_xticks([0, 1], ['Research paper', 'Anthropic article'])
    ax.set_xlim(-0.45, 1.45)
    ax.set_title(title, loc='left', fontsize=9.5, fontweight='bold', pad=18)
    ax.text(0.0, 1.015, f'article higher in {int((a > p).sum())} of {len(common)} pairs', transform=ax.transAxes,
            ha='left', va='bottom', fontsize=8, color=INK2)
    tidy(ax, 'y')
    ax.spines['left'].set_visible(False)
fig.suptitle('Each article against the research paper it accompanies (20 pairs)', x=0.0, ha='left', fontsize=11,
             fontweight='bold', y=1.06)
save(fig, 'fig4_paired')

# ---- Figure 5: what is Anthropic's own - against press releases and against a peer AI lab -----------------
FEAT5 = [('FPP1', 'First-person pronouns'), ('[CONT]', 'Contractions'), ('RB', 'Adverbs'), ('PIT', 'Pronoun it'),
         ('VBD', 'Past tense'), ('[BEMA]', 'Be as main verb'), ('PRED', 'Predicative adjectives'), ('XX0', 'Negation'),
         ('THVC', 'That-clauses after verbs'), ('COND', 'Conditional clauses'), ('POMD+NEMD+PRMD', 'All modals'),
         ('[PASS]+[BYPA]', 'All passives'), ('PIN', 'Prepositions'), ('NN', 'Nouns'), ('JJ', 'Attributive adjectives'),
         ('PHC', 'Phrasal coordination'), ('[PRESP]', 'Present-participle clauses'), ('AWL', 'Word length')]
if 'd Anthropic vs DeepMind' in af.columns:
    y = np.arange(len(FEAT5))[::-1]
    fig, ax = plt.subplots(figsize=(7.0, 6.4))
    ax.axvspan(-0.5, 0.5, color='#f4f4f4', zorder=0)
    ax.axvline(0, color=INK2, lw=0.8, zorder=1)
    for corp, off in [('SPR', 0.14), ('DeepMind', -0.14)]:
        col = f'd Anthropic vs {corp}'
        x = af.loc[[f for f, _ in FEAT5], col].to_numpy(float)
        lo = af.loc[[f for f, _ in FEAT5], col + ' CI low'].to_numpy(float)
        hi = af.loc[[f for f, _ in FEAT5], col + ' CI high'].to_numpy(float)
        ax.hlines(y + off, lo, hi, color=C[corp], lw=1.2, zorder=2)
        ax.scatter(x, y + off, marker=MARK[corp], s=34, color=C[corp], edgecolor=SURFACE, linewidth=1, zorder=3,
                   label={'SPR': 'Anthropic vs science press releases', 'DeepMind': 'Anthropic vs Google DeepMind blog posts'}[corp])
    ax.set_yticks(y, [lab for _, lab in FEAT5])
    ax.set_ylim(-0.8, len(FEAT5) - 0.3)
    ax.set_xlabel("Cohen's d  (right: more frequent in Anthropic articles)", color=INK2)
    tidy(ax)
    ax.legend(loc='lower left', bbox_to_anchor=(-0.02, 1.0), ncol=2, frameon=False, fontsize=8, handletextpad=0.3)
    ax.set_title("What is Anthropic's own: against press releases and a peer AI lab", loc='left', fontsize=11,
                 fontweight='bold', pad=24)
    ax.text(0.0, -0.075, 'Bars: 95% bootstrap intervals (Anthropic resampled by team). Shaded: not key (|d| < 0.5).',
            fontsize=7.5, color=INK2, transform=ax.transAxes, va='top')
    save(fig, 'fig5_peer_lab')

# ---- Figure 6: change between years, within each team -----------------------------------------------------
if os.path.isdir(EARLIER):
    man = pd.read_csv(os.path.join(EARLIER, 'reference html', 'manifest.csv'))
    team_of = {f[:-5]: str(t).lower() for f, t in zip(man['file'].fillna(''), man['team'])}
    old = D['Anthropic 2024-25'].assign(team=lambda x: x['Filename'].map(team_of))
    now = D['Anthropic']
    teams = sorted(set(old['team']) & set(now['team']))

    def spread(vals, gap):
        """Label positions at least `gap` apart, as close as possible to their points (simple repel)."""
        order_ = np.argsort(vals)
        pos = np.array(vals, float)[order_]
        for _ in range(200):
            moved = False
            for i in range(1, len(pos)):
                if pos[i] - pos[i - 1] < gap:
                    push = (gap - (pos[i] - pos[i - 1])) / 2
                    pos[i - 1] -= push
                    pos[i] += push
                    moved = True
            if not moved:
                break
        out = np.empty(len(pos))
        out[order_] = pos
        return out

    fig, axes = plt.subplots(1, 2, figsize=(8.8, 4.4))
    fig.subplots_adjust(wspace=0.75)
    for ax, dim, title in [(axes[0], 'Dimension1', 'Dimension 1 (higher = more involved)'),
                           (axes[1], 'Dimension2', 'Dimension 2 (higher = more narrative)')]:
        ends = []
        for t in teams:
            o, n = old[old.team == t][dim].mean(), now[now.team == t][dim].mean()
            ax.plot([0, 1], [o, n], color='#c9c9c9', lw=1.2, zorder=1)
            ax.scatter([0], [o], s=34, facecolor='none', edgecolor='#2370cd', linewidth=1.2, zorder=3)
            ax.scatter([1], [n], s=34, color=C['Anthropic'], edgecolor=SURFACE, linewidth=1, zorder=3)
            ends.append(n)
        lo_, hi_ = min(old[dim].groupby(old.team).mean().min(), min(ends)), max(old[dim].groupby(old.team).mean().max(), max(ends))
        ys = spread(ends, gap=(hi_ - lo_) * 0.075)
        for t, n, yl in zip(teams, ends, ys):
            ax.plot([1.02, 1.09], [n, yl], color=GRID, lw=0.8, zorder=1)
            ax.text(1.11, yl, f'{t.title()} ({(old.team == t).sum()} / {(now.team == t).sum()})', va='center',
                    fontsize=7.2, color=INK)
        ax.set_xticks([0, 1], ['2024-25', '2025-26'])
        ax.set_xlim(-0.3, 1.0)
        ax.set_title(title, loc='left', fontsize=9.5, fontweight='bold', pad=8)
        tidy(ax, 'y')
        ax.spines['left'].set_visible(False)
    fig.suptitle('Team means in the two years (articles per team: earlier / later)', x=0.0, ha='left', fontsize=11,
                 fontweight='bold', y=1.03)
    save(fig, 'fig6_years')
print('figures written to', OUT)
