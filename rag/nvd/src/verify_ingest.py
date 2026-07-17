from pymilvus import connections, Collection, utility

connections.connect(host='localhost', port='19530', timeout=5)

for coll_name in ['nvd_cve', 'mitre_attack']:
    if utility.has_collection(coll_name):
        col = Collection(coll_name)
        col.load()
        print(f"{coll_name}: {col.num_entities} entities")
        if coll_name == 'nvd_cve':
            results = col.query(expr='', output_fields=['cve_id', 'description'], limit=3)
            for r in results:
                desc = r.get('description', '') or ''
                print(f"  {r['cve_id']}: {desc[:80]}")
    else:
        print(f"{coll_name}: NOT FOUND")
