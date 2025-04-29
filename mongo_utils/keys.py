import os
from pymongo import MongoClient
from pymongo.encryption import ClientEncryption
from bson.codec_options import CodecOptions

uri = "mongodb://localhost:27017"
client = MongoClient(uri)
master_key = os.urandom(96)
kms_providers = {
    "local": {
        "key": master_key
    }
}
# توليد المفاتيح
key_vault_namespace = "encryption.__keyVault"
client_encryption = ClientEncryption(
    kms_providers,
    key_vault_namespace,
    client,
    CodecOptions()
)
data_key_id = client_encryption.create_data_key(
    "local",
    key_alt_names=["myDataKey"]
)

print(master_key)
print(data_key_id)

with open("keys.bin", "wb") as f:
    f.write(master_key + data_key_id)




print("✅ تم حفظ المفاتيح المشفرة بنجاح في `.env`!")

with open("keys.bin", "rb") as f:
    binary_data = f.read()

# تقسيم البيانات إلى `master_key` و `data_key`
master_key_restored = binary_data[:96]  # أول 96 بايت للمفتاح الرئيسي
data_key_restored = binary_data[96:]  # باقي البيانات لمفتاح التشفير

print("🔐 Master Key:", master_key_restored)
print("🔐 Data Key:", data_key_restored)

