from pymilvus import MilvusClient
c = MilvusClient(uri='http://milvus:19530')
print('Collections:', c.list_collections())
