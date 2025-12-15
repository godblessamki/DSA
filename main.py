# main.py
import random
import math
import hashlib
import base64


class RSACipher:
    """RSA šifra s elektronickým podpisem - DSA projekt"""
    
    def __init__(self):
        self.public_key = None
        self.private_key = None
    
    # ========== GENEROVÁNÍ KLÍČŮ ==========
    
    def generate_keys(self, digit_count=80):
        """Generuje RSA klíče (veřejný a soukromý)"""
        # Generování dvou prvočísel p a q
        p = self._generate_prime(digit_count)
        q = self._generate_prime(digit_count)
        while p == q:
            q = self._generate_prime(digit_count)
        
        # Výpočet n a φ(n)
        n = p * q
        phi_n = (p - 1) * (q - 1)
        
        # Výběr e a výpočet d
        e = self._choose_e(phi_n)
        d = self._calculate_d(e, phi_n)
        
        # Uložení klíčů
        self.public_key = (n, e)
        self.private_key = (n, d)
        
        return self.public_key, self.private_key
    
    def _generate_prime(self, digit_count):
        """Generuje náhodné prvočíslo s daným počtem číslic"""
        min_val = 10 ** (digit_count - 1)
        max_val = 10 ** digit_count - 1
        
        while True:
            num = random.randint(min_val, max_val)
            if num % 2 == 0:
                num += 1
            if self._is_prime(num):
                return num
    
    def _is_prime(self, n, k=10):
        """Miller-Rabin test prvočíselnosti"""
        if n < 2:
            return False
        if n == 2 or n == 3:
            return True
        if n % 2 == 0:
            return False
        
        # Rozklad n-1 = 2^r * d
        r, d = 0, n - 1
        while d % 2 == 0:
            r += 1
            d //= 2
        
        # k iterací testu
        for _ in range(k):
            a = random. randint(2, n - 2)
            x = pow(a, d, n)
            
            if x == 1 or x == n - 1:
                continue
            
            for _ in range(r - 1):
                x = pow(x, 2, n)
                if x == n - 1:
                    break
            else: 
                return False
        
        return True
    
    def _choose_e(self, phi_n):
        """Zvolí veřejný exponent e"""
        e = 65537
        if e < phi_n and math.gcd(e, phi_n) == 1:
            return e
        
        e = 3
        while e < phi_n:
            if math.gcd(e, phi_n) == 1:
                return e
            e += 2
        
        raise ValueError("Nelze najít vhodné e!")
    
    def _calculate_d(self, e, phi_n):
        """Vypočítá privátní exponent d pomocí rozšířeného Euklidova algoritmu"""
        def extended_gcd(a, b):
            if a == 0:
                return b, 0, 1
            gcd, x1, y1 = extended_gcd(b % a, a)
            x = y1 - (b // a) * x1
            y = x1
            return gcd, x, y
        
        gcd, x, _ = extended_gcd(e, phi_n)
        
        if gcd != 1:
            raise ValueError("Modulární inverze neexistuje!")
        
        return x % phi_n
    
    # ========== EXPORT/IMPORT KLÍČŮ ==========
    
    def export_public_key(self):
        """Exportuje veřejný klíč do formátu pro uložení"""
        if not self.public_key:
            raise ValueError("Veřejný klíč nebyl vygenerován!")
        
        n, e = self.public_key
        key_data = f"{n},{e}"
        key_base64 = base64.b64encode(key_data.encode()).decode()
        return f"RSA {key_base64}"
    
    def export_private_key(self):
        """Exportuje soukromý klíč do formátu pro uložení"""
        if not self.private_key:
            raise ValueError("Soukromý klíč nebyl vygenerován!")
        
        n, d = self. private_key
        key_data = f"{n},{d}"
        key_base64 = base64.b64encode(key_data.encode()).decode()
        return f"RSA {key_base64}"
    
    def import_public_key(self, key_string):
        """Importuje veřejný klíč ze souboru"""
        if not key_string.startswith("RSA "):
            raise ValueError("Neplatný formát veřejného klíče!")
        
        key_base64 = key_string[4: ].strip()
        key_data = base64.b64decode(key_base64).decode()
        n, e = map(int, key_data.split(','))
        self.public_key = (n, e)
        
        return self.public_key
    
    def import_private_key(self, key_string):
        """Importuje soukromý klíč ze souboru"""
        if not key_string.startswith("RSA "):
            raise ValueError("Neplatný formát soukromého klíče!")
        
        key_base64 = key_string[4:].strip()
        key_data = base64.b64decode(key_base64).decode()
        n, d = map(int, key_data.split(','))
        self.private_key = (n, d)
        
        return self.private_key
    
    # ========== ELEKTRONICKÝ PODPIS ==========
    
    def sign_file(self, file_path, private_key=None):
        """
        Vytvoří elektronický podpis souboru pomocí SHA3-512 a RSA
        
        Postup:
        1. Načtení souboru v binárním režimu ('rb')
        2. Výpočet SHA3-512 hashe (Keccak)
        3. Šifrování hashe soukromým klíčem (d)
        4. Vrácení podpisu v base64
        
        Returns:
            str:  Podpis ve formátu "RSA_SHA3-512 <base64>"
        """
        if private_key is None:
            private_key = self.private_key
        
        if not private_key:
            raise ValueError("Soukromý klíč nebyl vygenerován!")
        
        # Načtení souboru v binárním režimu
        with open(file_path, 'rb') as f:
            file_data = f.read()
        
        # Výpočet SHA3-512 hashe (Keccak)
        hash_obj = hashlib.sha3_512(file_data)
        hash_bytes = hash_obj.digest()
        hash_int = int.from_bytes(hash_bytes, byteorder='big')
        
        # Šifrování hashe soukromým klíčem
        n, d = private_key
        
        # Kontrola velikosti
        if hash_int >= n:
            n_bits = n.bit_length()
            n_digits = len(str(n))
            raise ValueError(
                f"Hash SHA3-512 je příliš velký pro tento klíč!\n\n"
                f"Hash má 512 bitů (~155 číslic)\n"
                f"Váš klíč 'n' má jen {n_bits} bitů ({n_digits} číslic)\n\n"
                f"Pro podpis souborů použijte minimálně 60 číslic.\n"
                f"Doporučeno: 80-100 číslic."
            )
        
        # Podpis:  signature = hash^d mod n
        signature_int = pow(hash_int, d, n)
        
        # Převod na base64
        signature_bytes = signature_int.to_bytes(
            (signature_int.bit_length() + 7) // 8, 
            byteorder='big'
        )
        signature_base64 = base64.b64encode(signature_bytes).decode()
        
        # Formát: "RSA_SHA3-512 <base64>"
        return f"RSA_SHA3-512 {signature_base64}"
    
    def verify_signature(self, file_path, signature_string, public_key=None):
        """
        Ověří elektronický podpis souboru
        
        Postup: 
        1. Načtení souboru a výpočet jeho SHA3-512 hashe
        2. Dešifrování podpisu veřejným klíčem (e)
        3. Porovnání hashů
        
        Returns:
            bool: True pokud je podpis platný, False jinak
        """
        if public_key is None:
            public_key = self.public_key
        
        if not public_key:
            raise ValueError("Veřejný klíč nebyl načten!")
        
        # Kontrola formátu podpisu
        if not signature_string.startswith("RSA_SHA3-512 "):
            raise ValueError("Neplatný formát podpisu!")
        
        # Výpočet hashe souboru
        with open(file_path, 'rb') as f:
            file_data = f.read()
        
        hash_obj = hashlib.sha3_512(file_data)
        hash_bytes = hash_obj.digest()
        hash_int = int.from_bytes(hash_bytes, byteorder='big')
        
        # Dekódování podpisu z base64
        signature_base64 = signature_string[13:].strip()
        signature_bytes = base64.b64decode(signature_base64)
        signature_int = int.from_bytes(signature_bytes, byteorder='big')
        
        # Dešifrování podpisu veřejným klíčem
        n, e = public_key
        decrypted_hash_int = pow(signature_int, e, n)
        
        # Porovnání hashů
        return hash_int == decrypted_hash_int


if __name__ == "__main__": 
    from gui import main
    main()