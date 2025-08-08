corp_suffixes = [
    "llc", "llp", "landbank", "land bank", "corp", "corporation", "corp.",
    "inc", "inc.", "incorporated", "ltd", "limited", "trust", "ts", "tr",
    "assoc", "assn", "association", "assoc.", "associates", "associate",
    "company", "enterprises", "enterprise", "rental", "equity", "invest",
    "partners", "partnership", "holding", "management", "lp", "d/b/a",
    "realty", "properties", "securities", "solutions", "services",
    "apartments", "mortgage", "holdings", "town", "dept", "dept.",
    "city", "state", "county", "real estate"
] 

def build_name_map(doc):
    name_maps = []
    last_seen_last_name = None
    ents = list(doc.ents)
    i = 0

    while i < len(ents):
        ent = ents[i]

        # --- ORG handling with semicolon stopper ---
        if ent.label_ == "ORG":
            org_tokens = []
            raw_tokens = []

            while i < len(ents) and ents[i].label_ == "ORG":
                ent = ents[i]
                end_token_idx = ent.end

                if end_token_idx < len(doc) and doc[end_token_idx].text == ";":
                    org_tokens.extend([t.text.lower() for t in ent])
                    raw_tokens.extend([t.text for t in ent])
                    i += 1
                    break

                org_tokens.extend([t.text.lower() for t in ent])
                raw_tokens.extend([t.text for t in ent])
                i += 1

            name_tokens = org_tokens[:-1] if len(org_tokens) > 1 else []
            company_tokens = [org_tokens[-1]] if org_tokens else []

            org_type_tags = ["organization"]
            for token in org_tokens:
                if token in corp_suffixes:
                    org_type_tags.extend([t for t in corp_suffixes if token in t])

            name_maps.append({
                "type": "organization",
                "tokens": {
                    "name": name_tokens,
                    "company": company_tokens
                },
                "full_name": " ".join(raw_tokens),
                "organization_type": list(set(org_type_tags))
            })
            continue

        # LAST name tracker
        if ent.label_ == "LAST":
            last_name_parts = [ent.text.title()]
            i += 1

            while i < len(ents) and ents[i].label_ == "LAST":
                last_name_parts.append(ents[i].text.title())
                i += 1

            last_seen_last_name = " ".join(last_name_parts)
            continue

        # FIRST name triggers person map
        if ent.label_ == "FIRST":
            current = {
                "first_name": ent.text.title(),
                "last_name": last_seen_last_name,
                "middle_name": None,
                "suffix": None
            }
            i += 1

            while i < len(ents) and ents[i].label_ not in {"FIRST", "LAST", "ORG"}:
                if ents[i].label_ == "MIDDLE":
                    current["middle_name"] = ents[i].text.title()
                elif ents[i].label_ == "SUFFIX":
                    current["suffix"] = ents[i].text.title()
                i += 1

            name_maps.append({
                "type": "person",
                "tokens": {
                    "name": list(filter(None, [
                        current["first_name"].lower() if current["first_name"] else None,
                        current["middle_name"].lower() if current["middle_name"] else None,
                        current["last_name"].lower() if current["last_name"] else None
                    ]))
                },
                "full_name": " ".join(filter(None, [
                    current["last_name"],
                    current["first_name"],
                    current["middle_name"],
                    current["suffix"]
                ])),
                "first_name": current["first_name"],
                "middle_name": current["middle_name"],
                "last_name": current["last_name"],
                "suffix": current["suffix"]
            })
            continue

        i += 1

    return {"joint_name_map": {"name_maps": name_maps}}
