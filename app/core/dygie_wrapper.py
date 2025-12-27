# app/core/dygie_wrapper.py
"""
Optional DyGIE++ wrapper. Use only if you want stronger relation extraction.
Install instructions are heavy; see README if you enable this.

Usage:
    predictor = load_predictor()
    result = predictor.predict(document=full_text)
    # parse result['relations'] and result['entities']
"""

# This file is intentionally minimal and documented. Installing and using
# DyGIE++ requires allennlp + model tarball. If you want this, ask and I will
# provide a dockerized example. For now we keep a placeholder.

def load_predictor():
    raise NotImplementedError("DyGIE++ integration is optional. Ask me to enable it and I'll add the predictor downloader and code.")
