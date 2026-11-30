r"""
entities.py  -  spaCy NER + gazetteer + graph ke port nodes se matching.
Synthetic graph ki COMPANY names fictional hain, isliye real companies match nahi hongi;
ports (real naam) aur countries match hote hain.
"""
import re

import spacy
from rapidfuzz import fuzz, process

KEEP_LABELS = {"ORG", "GPE", "LOC", "FAC"}
_nlp = None


def get_nlp():
    global _nlp
    if _nlp is None:
        try:
            _nlp = spacy.load("en_core_web_sm")
        except OSError:
            raise SystemExit("spaCy model nahi mila: python -m spacy download en_core_web_sm")
    return _nlp


def extract_mentions(text):
    """spaCy se (text, label) ki list."""
    return [(e.text, e.label_) for e in get_nlp()(text).ents if e.label_ in KEEP_LABELS]


class NodeMatcher:
    def __init__(self, nodes):
        info = nodes.set_index("node_id")
        ports = nodes[nodes["node_type"] == "Port"]
        self.city_to_id = {}                         # "rotterdam" -> node_id (pehla)
        for nid, name in zip(ports["node_id"], ports["name"]):
            city = re.sub(r"^port of ", "", name, flags=re.I)
            city = re.sub(r"\s+T\d+$", "", city).lower()
            self.city_to_id.setdefault(city, nid)
        self.city_of = {nid: c for c, nid in self.city_to_id.items()}
        self.names = info["name"].to_dict()
        self.country_ports = {}                      # "germany" -> [port node_ids]
        for c, nid in self.city_to_id.items():
            self.country_ports.setdefault(str(info.loc[nid, "country"]).lower(), []).append(nid)

    def _hit(self, nid, method, score):
        return {"node_id": nid, "name": self.names[nid], "city": self.city_of[nid],
                "method": method, "score": score}

    def match(self, text, mentions):
        low = text.lower()
        # Candidates: spaCy ke naam + gazetteer (text mein port city ka naam)
        cands = {re.sub(r"^port of ", "", m.lower()).strip() for m, _ in mentions}
        cands |= {c for c in self.city_to_id if re.search(rf"\b{re.escape(c)}\b", low)}
        hits = {}
        for c in cands:
            if c in self.city_to_id:
                nid = self.city_to_id[c]
                hits[nid] = self._hit(nid, "exact", 100)
            else:                                    # thodi spelling galti chalegi (score >= 90)
                best = process.extractOne(c, list(self.city_to_id), scorer=fuzz.ratio, score_cutoff=90)
                if best:
                    nid = self.city_to_id[best[0]]
                    hits[nid] = self._hit(nid, "fuzzy", round(best[1]))
        if hits:
            return list(hits.values())
        for country, ids in self.country_ports.items():    # port nahi mila, desh mila
            if re.search(rf"\b{re.escape(country)}\b", low):
                for nid in ids[:3]:                        # approximation: zyada se zyada 3 ports
                    hits[nid] = self._hit(nid, "country", 70)
        return list(hits.values())