"""Verkaufswege je ads.txt-Zeile und Vermarkter je Website.

Eine ads.txt-Zeile wird über (SSP, Seller-ID) im sellers.json-Snapshot desselben Monats nachgeschlagen.
"""
import json
from pathlib import Path

from domains import registrable_domain

ROOT = Path(__file__).resolve().parent.parent
GOOGLE = "google.com"
CONFIDENTIAL = "vertraulich"


def account_index(rows):
    """(ssp, seller_id) -> Konto. Bei doppelter ID gewinnt der erste PUBLISHER-Eintrag, sonst der erste."""
    idx = {}
    for r in rows:
        key = (r["ssp"], r["seller_id"])
        acc = {"domain": r["domain_clean"], "type": r["seller_type"], "name": r["name"],
               "confidential": r["is_confidential"] == "ja"}
        old = idx.get(key)
        if old is None or (old["type"] != "PUBLISHER" and acc["type"] == "PUBLISHER"):
            idx[key] = acc
    return idx


def sales_path(website, relation, account, psl):
    if account is None:
        return "unbekannt"
    if account["type"] == "INTERMEDIARY" and account["domain"] == GOOGLE:
        return "google"
    if account["domain"] and registrable_domain(account["domain"], psl) == website:
        return "selbst"
    if relation == "RESELLER":
        return "reseller"
    return "vermarkter"


def owner_key(account, groups, psl):
    if not account["domain"]:
        return CONFIDENTIAL
    d = registrable_domain(account["domain"], psl) or account["domain"]
    return groups.get(d, d)


# Ohne MANAGERDOMAIN gilt als Sales House, wer bei mindestens MIN_SSPS SSPs DIRECT-Konten hat
# und bei mindestens FACTOR-mal so vielen wie der nächste Kandidat. Ein Sales House bringt meist
# den ganzen Stack mit, ein Intermediär nur ein oder zwei Konten.
MIN_SSPS = 3
FACTOR = 2


def manager_keys(managerdomain, groups, psl):
    """MANAGERDOMAIN-Angabe ("a.de|www.b.de") -> Gruppen-IDs wie bei owner_key."""
    out = set()
    for m in managerdomain.split("|"):
        m = m.strip().lower().split(",")[0].strip()
        if m:
            d = registrable_domain(m, psl) or m
            out.add(groups.get(d, d))
    return out


def pick_sales_house(candidates, managers):
    """Kandidat -> Menge seiner SSPs. Gibt (Sales-House-IDs, "manager" | "ssps" | "") zurück."""
    cands = {k: v for k, v in candidates.items() if k != CONFIDENTIAL}
    named = managers & set(cands)
    if named:
        return named, "manager"
    ranked = sorted((len(v) for v in cands.values()), reverse=True)
    if ranked and ranked[0] >= MIN_SSPS and ranked[0] >= FACTOR * (ranked[1] if len(ranked) > 1 else 0):
        return {k for k, v in cands.items() if len(v) == ranked[0]}, "ssps"
    return set(), ""


def load_groups(path=None):
    """Gibt (Domain -> Gruppen-ID, Gruppen-ID -> Name) aus config/vermarkter.json zurück."""
    p = Path(path or ROOT / "config" / "vermarkter.json")
    if not p.exists():
        return {}, {}
    data = json.loads(p.read_text(encoding="utf-8"))
    return ({d: g["id"] for g in data for d in g["domains"]}, {g["id"]: g["name"] for g in data})


def site_vermarkter(website, lines, index, groups, psl):
    owners = set()
    for ln in lines:
        acc = index.get((ln["ssp"], ln["seller_id"]))
        if sales_path(website, ln["relation"], acc, psl) == "vermarkter":
            owners.add(owner_key(acc, groups, psl))
    return sorted(owners)
