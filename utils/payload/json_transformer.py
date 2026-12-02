"""
Assemble le JSON customer a partir d'un dict de DataFrames + mapping.yaml.
Aucun acces DB : tout est filtre/joint en memoire.

dfs : { "customer_query_new": df, "alias_query_new": df, ... }
       cle = nom de la query, colonnes = alias SQL.

Modele de noeud (mapping.yaml) :
  df          : cle du DataFrame dans `dfs`
  type        : object  -> 1 dict
                array   -> liste de dicts
                list    -> liste de scalaires (ex: ["CT__1","CT__2"]) ; cf. 'value'
  value       : (type list) colonne du df a extraire comme scalaire
  filter_on   : colonne du df a matcher contre la valeur parente (FK directe)
  param_from  : cle du contexte dont la valeur sert au filtre
  link        : jointure many-to-many via table de liaison :
                  link.df / link.parent_on / link.param_from / link.child_on
                  + node.match = colonne du df enfant matchee contre child_on
  provides    : { cle_contexte : colonne }  -> ids exposes aux descendants
  fields      : { cle_json : colonne }       -> projection + renommage
  children    : noeuds imbriques

  Sans filter_on/link -> on prend toutes les lignes du df (cas df scope customer).

  >>> Pour evoluer le JSON, on touche UNIQUEMENT mapping.yaml. <<<
"""

import json
import yaml
import pandas as pd


def _na(value):
    """NaN/NaT pandas -> None pour un JSON propre."""
    if isinstance(value, (list, dict)):
        return value
    return None if pd.isna(value) else value


def _filtered_df(dfs, node, context):
    """Renvoie le df du noeud, filtre selon link / filter_on."""
    df = dfs.get(node["df"])
    if df is None:
        raise KeyError(f"DataFrame manquant pour le noeud : {node['df']}")

    if node.get("link"):
        link = node["link"]
        ldf = dfs.get(link["df"])
        if ldf is None:
            raise KeyError(f"DataFrame de liaison manquant : {link['df']}")
        parent_value = context.get(link["param_from"])
        child_ids = set(ldf.loc[ldf[link["parent_on"]] == parent_value, link["child_on"]])
        df = df[df[node["match"]].isin(child_ids)]

    elif node.get("filter_on"):
        col = node["filter_on"]
        if col not in df.columns:
            raise KeyError(
                f"Colonne de jointure '{col}' absente du df '{node['df']}' "
                f"(ajoute-la au SELECT)."
            )
        df = df[df[col] == context.get(node["param_from"])]

    return df


def _build(dfs, node, context):
    """Construit la liste des objets (dicts) d'un noeud, recursif."""
    df = _filtered_df(dfs, node, context)
    objects = []

    for _, row in df.iterrows():
        local_ctx = dict(context)
        for ctx_key, column in node.get("provides", {}).items():
            local_ctx[ctx_key] = row.get(column)

        obj = {
            json_key: _na(row.get(column))
            for json_key, column in node.get("fields", {}).items()
        }

        for child_key, child in node.get("children", {}).items():
            ctype = child.get("type")
            if ctype == "list":
                # tableau de scalaires : on extrait une seule colonne
                cdf = _filtered_df(dfs, child, local_ctx)
                obj[child_key] = [_na(v) for v in cdf[child["value"]].tolist()]
            else:
                built = _build(dfs, child, local_ctx)
                if ctype == "object":
                    obj[child_key] = built[0] if built else None
                else:
                    obj[child_key] = built
    
        objects.append(obj)

    return objects


def build_customer_json(dfs, config_path="mapping.yaml", seed=None):
    """Renvoie le dict complet du customer (ou None)."""
    with open(config_path, encoding="utf-8") as f:
        config = yaml.safe_load(f)
    objects = _build(dfs, config, seed or {})
    return objects[0] if objects else None



# ------------------------------------------------------------------------
# DEMO : DataFrames synthetiques pour prouver l'assemblage de bout en bout
# ------------------------------------------------------------------------

if __name__ == "__main__":
    from custom_api.liq_db import LiqDB
    from utils.const import SERVER, DATABASE
    import os
    import queries.sql_queries as sq

    with LiqDB(server=SERVER, database=DATABASE, login=os.getenv("LIQ_LOGIN"),
               password=os.getenv("LIQ_PASSWORD")) as liq_db:
        customer_name = "Update BORROWER SE9999999"
        customer_df = liq_db.execute(sq.customer_query_new, params=(customer_name,))
        customer_id = customer_df.iloc[0, 0]
        alias_df = liq_db.execute(sq.alias_query_new, params=(customer_id,))
        mis_df = liq_db.execute(sq.mis_code_query_new, params=(customer_id,))
        locations_df = liq_db.execute(sq.locations_query_new, params=(customer_id,))
        profile_df = liq_db.execute(sq.profile_query_new, params=(customer_id,))
        contact_df = liq_db.execute(sq.contact_query_new, params=(customer_id,))
        address_df = liq_db.execute(sq.address_query_new, params=(customer_id,))
        adress_2_df = liq_db.execute(sq.address_query2_new, params=(customer_id,))
        rmi_root_df = liq_db.execute(sq.rmi_root_query_new, params=(customer_id,))
        sg_df = liq_db.execute(sq.sg_query_new, params=(customer_id,))
        sg_assoc_df = liq_db.execute(sq.sg_assoc_query_new, params=(customer_id,))
        rmi_message_df = liq_db.execute(sq.rmi_message_query_new)
        contact_location_df = liq_db.execute(sq.contact_location_query_new, params=(customer_id,))
        rmi_location_df = liq_db.execute(sq.rmi_location_query_new, params=(customer_id,))
        sg_rmi_df = liq_db.execute(sq.sg_rmi_query_new, params=(customer_id,))
        rmi_swift_role_df = liq_db.execute(sq.swift_role_query_new)
    dfs = {
        "customer_query_new": customer_df,
        "alias_query_new": alias_df,
        "mis_code_query_new": mis_df,
        "profile_query_new": profile_df,
        "contact_query_new": contact_df,
        "address_query_new": address_df,
        "locations_query_new": locations_df,
        "address_query2_new": adress_2_df,
        "rmi_root_query_new": rmi_root_df,
        "sg_query_new": sg_df,
        "sg_assoc_query_new": sg_assoc_df,
        "rmi_message_query_new": rmi_message_df,
        "contact_location_query_new": contact_location_df,
        "rmi_location_query_new": rmi_location_df,
        "sg_rmi_query_new": sg_rmi_df,
        "swift_role_query_new": rmi_swift_role_df
    }
    result = build_customer_json(dfs, config_path="customer_mapping.yaml")
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
