from pathlib import Path
import base64

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

arquivo = Path(".vapid_private.pem")

if arquivo.exists():
    print("A chave privada ja existe. Nao vou sobrescrever.")
    raise SystemExit(1)

chave = ec.generate_private_key(ec.SECP256R1())

privada = chave.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
)

publica = chave.public_key().public_bytes(
    encoding=serialization.Encoding.X962,
    format=serialization.PublicFormat.UncompressedPoint,
)

arquivo.write_bytes(privada)

publica_b64 = base64.urlsafe_b64encode(publica).decode("ascii").rstrip("=")

print("Chaves VAPID geradas com sucesso!")
print("Arquivo privado salvo localmente: .vapid_private.pem")
print("CHAVE PUBLICA:")
print(publica_b64)
