"""MFTE trial, fallback for batches that MFTE cannot finish. In two batches of press releases, Stanza's batched
tagging of a 10-file chunk exhausted memory (3.5 GB, killed by the kernel), although each of those files tags in
under 1 GB on its own. MFTE has its own fallback for a failed chunk - tag its files one at a time - but it is only
triggered by a Python exception, not by the kernel's out-of-memory kill. This script runs that same fallback:
MFTE's own function (process_files_list_chunk_for_stanza) on one file at a time, with MFTE's Stanza settings, for
every file of a batch not yet POS-tagged. MFTE is then rerun on the batch: it skips the POS-tagged files and does
its own feature tagging and counts.
  ~/mfte-env/bin/python tag_one_by_one.py <batch folder>
"""
import glob, os, sys
import stanza
from MFTE import process_files_list_chunk_for_stanza

src = sys.argv[1].rstrip('/')
out = src + '_MFTE/POS_Tagged/'
os.makedirs(out, exist_ok=True)
todo = [f for f in sorted(glob.glob(os.path.join(src, '*.txt'))) if not os.path.exists(out + os.path.basename(f))]
nlp = stanza.Pipeline('en', processors='tokenize,pos', download_method=stanza.pipeline.core.DownloadMethod.REUSE_RESOURCES,
                      logging_level='WARN', verbose=False, use_gpu=True)    # as MFTE (no GPU here, so CPU)
for f in todo:
    process_files_list_chunk_for_stanza([f], nlp, out, '', extended_constituency=False)
print(f'{os.path.basename(src)}: POS-tagged {len(todo)} files one at a time')
