from Crypto.Util.number import GCD,long_to_bytes,isPrime,inverse,isPrime
from factordb.factordb import FactorDB
from colorama import Style,Fore
from Cryptodome.Util import number
from Crypto.PublicKey import RSA
from itertools import combinations
import gmpy2
from math import isqrt
import math
import sys 
import time
from random import randint
from sage.all import *
from cryptography import x509
##FF : Fully Factored (the number is completely factored into primes)
##CF : Composite with some factors known (incompletely factored)
##C : Composite , but no factpr are know yet
##p : Defintiely prime : P 
##PRP : Probably prime
##U : Unknown Status 
##Unit : The number is unit(specifically for the number 1 )
# n is p^2 
def helloman(n : str) : 
    if n.startswith("0x") : 
        x = n[2:]
        y = bytes.fromhex(x)
        z = int.from_bytes(y)
        return z
    return int(n)
def legendre_symbol(a, p) -> int:
    ls = pow(a, (p - 1) // 2, p)
    return -1 if ls == p - 1 else ls
def modular_sqrt(n, p):
    n %= p
    if n == 0:
        return (0, 0)
    if p == 2:
        return (n, n)
    if legendre_symbol(n, p) != 1:
        return None
    if p % 4 == 3:
        r = pow(n, (p + 1) // 4, p)
        return (r, p - r)
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while legendre_symbol(z, p) != -1:
        z += 1
    m = s
    c = pow(z, q, p)
    t = pow(n, q, p)
    r = pow(n, (q + 1) // 2, p)
    while t != 1:
        t2i, i = t, 0
        for i in range(1, m):
            t2i = pow(t2i, 2, p)
            if t2i == 1:
                break
        b = pow(c, 1 << (m - i - 1), p)
        m = i
        c = (b * b) % p
        t = (t * c) % p
        r = (r * b) % p
    return r
def rsa(c,p) : 
    curr = [c]
    for _ in range(4):
        next_curr = []
        for val in curr:
            res = modular_sqrt(val, p)
            if res is not None:
                if isinstance(res, tuple):
                    next_curr.extend(res)
                else:
                    next_curr.append(res)
                    next_curr.append((p - res) % p)
        curr = list(set(next_curr))
    word = input("[+] can guess the word in message : ").encode('utf-8')
    for m in curr:
        try:
            hex_str = hex(m)[2:]
            if len(hex_str) % 2 != 0: hex_str = '0' + hex_str
            b = bytes.fromhex(hex_str)
            if word in b:
                b.decode('utf-8',errors='ignore')
                return b
        except:
            pass
def Nprime(c,e,n) : 
    phi = n-1
    if GCD(e,phi)!=1 : 
        print("[+] gcd btween e and n not equal 1 ")
        print("[+] program run Modular Square root ")
        x = rsa(c,n) 
        print(f"[+] Flag : ",x)
        sys.exit()
    d = pow(e,-1,phi)
    m = pow(c,d,n)
    print(m)
    x = long_to_bytes(m)
    print(Fore.CYAN+Style.BRIGHT+"[+]"+Style.RESET_ALL+x.decode('utf-8', errors='ignore'))
#Baby RSA 
def smallExpnentAttack(c,e):
    m,exact = gmpy2.iroot(c,e)
    if exact == True : 
        x = long_to_bytes(int(m))
        print(Fore.CYAN+Style.BRIGHT+"[+]"+Style.RESET_ALL+x.decode('utf-8', errors='ignore'))
def normalRsa(n,c,e):
    try : 
        f = FactorDB(n)
        f.connect()
        print(Fore.CYAN+Style.BRIGHT+"[+]"+Style.RESET_ALL+"status : ",f.get_status())
        print(Fore.CYAN+Style.BRIGHT+"[+]"+Style.RESET_ALL+"factor : ", f.get_factor_list()) 
        factor = f.get_factor_list()
        p = factor[0]
        q = factor[1]
    except Exception : 
        p,q = bruteforce(n)
    try : 
        phi = (p-1)*(q-1)
        if GCD(phi,e) == 1: 
            print(Fore.CYAN+Style.BRIGHT+"[+]"+Style.RESET_ALL+"found inverse")
        d = pow(e,-1,phi)
        print(Fore.CYAN+Style.BRIGHT+"[+]"+Style.RESET_ALL+"d (inverse key) = ",d)
        m = pow(c,d,n)
        print(Fore.CYAN+Style.BRIGHT+"[+]"+Style.RESET_ALL+"message : ",m)
        try:
            flag = long_to_bytes(m)
            print(Fore.CYAN+Style.BRIGHT+"[+]"+Style.RESET_ALL+"Decrypted Message/Flag : ", flag.decode('utf-8', errors='ignore'))
        except Exception as err:
            print(Fore.RED+Style.BRIGHT+"[+]"+Style.RESET_ALL+"Could not convert to bytes:", err)
    except Exception : 
        print(Fore.RED+Style.BRIGHT+"[-]"+Style.RESET_ALL+"Error") 
def normalRsa1(n,c,e,phi):
    try : 
        if GCD(phi,e) == 1: 
            print(Fore.CYAN+Style.BRIGHT+"[+]"+Style.RESET_ALL+"found inverse")
        d = inverse(e, phi)
        m = pow(c,d,n)
        try:
            flag = long_to_bytes(m)
            print(Fore.CYAN+Style.BRIGHT+"[+]"+Style.RESET_ALL+"Decrypted Message/Flag : ", flag.decode('utf-8', errors='ignore'))
        except Exception as err:
            print(Fore.RED+Style.BRIGHT+"[+]"+Style.RESET_ALL+"Could not convert to bytes:", err)
    except Exception : 
        print(Fore.RED+Style.BRIGHT+"[-]"+Style.RESET_ALL+"Error") 
def ell(n,e,c,phi) : 
    d = inverse(e, phi)
    pt = pow(c, d, n)
    decrypted = long_to_bytes(pt)
    print(decrypted)
def wienerAttack (n,e,c=None) : 
    strtime = time.time()
    qs = []
    a = e
    b = n
    while True:
        q = a // b
        r = a % b
        qs.append(q)
        a = b
        b = r
        if r == 0:
            break
    k_list = []  
    d_list = []  
    h0, h1 = 0, 1
    k0, k1 = 1, 0
    for q in qs:
        h_next = q * h1 + h0
        k_next = q * k1 + k0
        k_list.append(h_next)
        d_list.append(k_next)
        h0 = h1
        h1 = h_next
        k0 = k1
        k1 = k_next
    for k, d in zip(k_list, d_list):
            if k == 0:
                continue
            if (e * d - 1) % k != 0:
                continue
            if time.time()- strtime >=60 :
                print("[+] Time out = 60 Wiener attack")
                return None,None
            phi = (e * d - 1) // k
            s = n - phi + 1
            delta = s * s - 4 * n
            if delta >= 0:
                root = math.isqrt(delta)
                if root * root == delta: 
                    p = (s + root) // 2
                    q = (s - root) // 2
                    if c == None : 
                        return p ,q 
                    m = pow(c, d, n)
                    print(f"[+] message = {m}")
                    length = (m.bit_length() + 7) // 8
                    flag = m.to_bytes(length, 'big')
                    return flag.decode('utf-8', errors='ignore')
def trialDivision(n) : 

    x = isqrt(n)
    p=x
    q=x
    while True:
        if n % p == 0 and isPrime(p) == True:
            break
        p=p+1
    while True:
        if n % q == 0 and isPrime(q) == True :
            break
        q=q-1
    if not (p*q == n) : 
        q = n//p 
    return p,q
def Pollard(n):
    strtime = time.time()
    timeout = 60
    B=100000
    if n % 2 == 0:
        return 2, n // 2        
    a = 2
    for k in range(2, B):
        if time.time() - strtime > timeout : 
            print(f"[+] Time out = {timeout} Pollard P-1")
            return None, None
        a = pow(a, k, n)
        p = GCD(a - 1, n)
        if 1 < p < n:
            return p, n // p
        elif p == n:
            break
    return None, None
def PollardRho(n) : 
    strtime = time.time()
    timeout = 60
    d = 0
    a = 2
    b = 2
    while True: 
        if time.time() - strtime>timeout :
            print(f"[+] Time out = {timeout} PollardRho")
            return None,None
        a = ((a**2)+1) %n
        b = ((b**2)+1) %n
        b = ((b**2)+1) %n
        d = GCD((a-b),n)
        if 1< d <n : 
            print("p = : ",d)
            q = n//d
            print("q = : ",q)
            n1 = d * q
            if n == n1 : 
                print(f"[+] {n1} = {d} x {q}: ",True)
            break 
    return q,d
def fermatFactorization(n) : 
    strtime = time.time()
    timeout = 60
    if n%2 == 0 : 
        print("[+] number is even")
        exit()
    rootN = isqrt(n)
    a = rootN
    if a*a < n : 
        a = a+1
    while True : 
        if time.time() - strtime>timeout :
            print(f"[+] Time out = {timeout} Fermat Factorization")
            return None,None
        result = (a**2)-n
        b = isqrt(result)
        if b*b == result : 
            if n == (a**2)-(b**2) : 
                p = a+b
                q = a-b
                print(f"[+] factor is a ={a} q ={b}")
                print(f"[+] factor is p = {p} q = {q}") 
                break
        a = a + 1
    return p,q
def factor(n) : 
    f = FactorDB(n)
    f.connect()
    x = f.get_status()
    y = f.get_factor_list()
    return x,y
def bruteforce(n) : 
    p, q = None, None
    if len(str(n)) <= 10:
        return trialDivision(n)
    print("[+] Faild trialDivision")
    if len(str(n)) <= 25:
        p, q = PollardRho(n)
        if p and q:
            return p, q
    print("[+] Faild Pollard Rho")
    p, q = fermatFactorization(n)
    if p and q:
        return p, q
    print("[+] Faild Fermat Factorization")
    p, q = Pollard(n)
    if p and q:
        return p, q
    print("[+] Faild Pollard P-1 ")
    put = input("[+] Do you have e y/n : ")
    if put == "y" : 
        e = input("[+] Enter e : ")
        p, q = wienerAttack(n, e)
        if p and q:
            return p, q
    print("[+] Faild Wiener Attack ")
    try:
        p, q = ECM(n)
    except Exception as err:
        print(f"[+] ECM failed or timed out: {err}")
    if p and q:
        print(f"[+] factor is p = {p}, q = {q}")
    else:
        print("[+] Factorization failed")
    return p, q
def factoringWithKnownTotient(n,phi) : 
    s= n - phi + 1
    delta = s**2 - 4 * n
    sqrt_delta = isqrt(delta)
    if sqrt_delta * sqrt_delta != delta:
        print("[+] wrong")
    else:
        p = (s + sqrt_delta) // 2
        q = (s - sqrt_delta) // 2
        print(f"[+] p = {p}")
        print(f"[+] q = {q}")
        print(f"[+] check (p * q == n): {p * q == n}")
        return p,q
@fork(timeout=60)
def ECM(n) :
    p =ecm.factor(Integer(n))
    q = 0
    return p ,q
def CRTRSA(c,dp,dq,p,q) : 
    qInv = pow(q,-1,p) 
    m1 = pow(c , dp, p)
    m2 = pow(c , dq, q)
    h = (qInv * (m1 - m2)) % p
    m = m2 + (h * q)
    print(f"[+] message : {m}")
def factorizationNgivenD(n,e,d) : 
    k = (e*d)-1
    while True : 
        g = randint(2,n-1)
        common = math.gcd(g, n)
        if 1 < common < n:
            p = common
            q = n // p
            print(f"[+] p = {p} q ={q}")
            return p , q 
        t = k//2
        while t % 2 == 0:
                t //= 2
                x = pow(g, t, n)
                if x > 1:
                    y = math.gcd(x - 1, n)
                    if 1 < y < n:
                        p = y
                        q = n // p
                        return p , q 
def rsawithe(n,e,c,phi) : 
    d_values = []
    for  i in e:
        d_i = inverse(i, phi)
        d_values.append(d_i)
    cipher_int = c
    for d_i in reversed(d_values):
        cipher_int = pow(cipher_int, d_i, n)
    flag_bytes = long_to_bytes(cipher_int)
    print(f"[+] message : {flag_bytes.decode()}")
def modularBionmials(e1,e2,c1,c2,N,a1,a2) : 
    q = GCD(pow(a2,(-e2 * e1),N) * pow(c2, e1, N) - pow(a1, (-e1 * e2), N) * pow(c1, e2, N), N)
    p = N//q
    return p ,q 
def egcd(a, b):
    if a == 0:
        return b, 0, 1
    g, y, x = egcd(b % a, a)
    return g, x - (b // a) * y, y


def sharedPrimeAttack(n1, e1, c1, n2, e2=None, c2=None):
    p = GCD(n1, n2)
    if p <= 1 or p == n1 or p == n2:
        return None
    q1 = n1 // p
    phi1 = (p - 1) * (q1 - 1)
    d1 = inverse(e1, phi1)
    m1 = pow(c1, d1, n1)
    print(Fore.CYAN + Style.BRIGHT + "[+]" + Style.RESET_ALL + f"Shared prime p = {p}")
    print(Fore.CYAN + Style.BRIGHT + "[+]" + Style.RESET_ALL + f"m1 = {m1}")
    print(Fore.CYAN + Style.BRIGHT + "[+]" + Style.RESET_ALL + f"Flag 1 : {long_to_bytes(m1).decode('utf-8', errors='ignore')}")
    q2 = n2 // p
    if e2 is not None and c2 is not None:
        phi2 = (p - 1) * (q2 - 1)
        d2 = inverse(e2, phi2)
        m2 = pow(c2, d2, n2)
        print(Fore.CYAN + Style.BRIGHT + "[+]" + Style.RESET_ALL + f"m2 = {m2}")
        print(Fore.CYAN + Style.BRIGHT + "[+]" + Style.RESET_ALL + f"Flag 2 : {long_to_bytes(m2).decode('utf-8', errors='ignore')}")
    return p, q1, q2


def commonModulusAttack(n, e1, c1, e2, c2):
    g, u, v = egcd(e1, e2)
    if g != 1:
        print(Fore.RED + Style.BRIGHT + "[-]" + Style.RESET_ALL + "gcd(e1, e2) != 1")
        return None
    part1 = pow(c1, u, n) if u >= 0 else pow(inverse(c1, n), -u, n)
    part2 = pow(c2, v, n) if v >= 0 else pow(inverse(c2, n), -v, n)
    m = (part1 * part2) % n
    print(Fore.CYAN + Style.BRIGHT + "[+]" + Style.RESET_ALL + f"m = {m}")
    print(Fore.CYAN + Style.BRIGHT + "[+]" + Style.RESET_ALL + f"Flag : {long_to_bytes(m).decode('utf-8', errors='ignore')}")
    return m
def solveTwoKeys(n1, e1, c1, n2, e2, c2=None):
    shared = sharedPrimeAttack(n1, e1, c1, n2, e2, c2)
    if shared is not None:
        return shared
    if n1 == n2 and c2 is not None:
        return commonModulusAttack(n1, e1, c1, e2, c2)
    print(Fore.RED + Style.BRIGHT + "[-]" + Style.RESET_ALL + "Neither shared-prime nor common-modulus attack applied.")
    return None
def hastadattack(nlist,e,clist) : 
    for grp in combinations(zip(nlist, clist), e):
        N = 1
        for x in grp:
            N *= x[0]
        M = 0
        for x in grp:
            ni, ci = x[0], x[1]
            Ni = N // ni
            try:
                ui = inverse(Ni, ni)
                M = (M + ci * ui * Ni) % N
            except ValueError:
                break
        else:
            m, exact = gmpy2.iroot(M, e)
            if exact:
                return "[+] Flag / Message:", long_to_bytes(int(m)).decode('utf-8', errors='ignore')
choose =input("[+] Do you want factor n or you have c,e,n and do you want attack f/a ?? :")
try : 
    if choose == "f" : 
        n = input("[+] Enter modulus : ")
        n = helloman(n)
        print("[+] n :",n)
        status , factor1 = factor(n) 
        if status == "FF" :
            print("[+] factor :",factor1)
            bruteforce(n)
        elif status =="C" :
            choose1 = input("[+] you know phi or Totient y/n : ") 
            if choose1 == "y" : 
                phi = input("[+] Enter phi : ")
                phi = helloman(phi)
                factoringWithKnownTotient(n,phi)
            else : 
                print("[+] Faild Factoring With Known Totient")
                bruteforce(n)
    elif choose == "a" : 
        print("="*45)
        print("\n[+] RSA-CRT Decryption (Fast using: p, q, dp, dq, c) ")
        print("[+] Standard RSA Attack (Given: n, e, c)")
        print("[+] Elliptic Curve Factorization Method(ECM)")
        print("[+] Factorization N given d (n,d,c,e)")
        print("[+] Modular Binomials (e1,e2,N,c1,c2,a1,a2")
        print("[+] Wiener's Attack (e,c,n)")
        print("[+] Hastad's Broadcast Attack k(n,e,c)")
        print("[+] Privacy Enhanced Mail (.pem) or (a whole bunch of base64)")
        print("[+] CERTainly not (.der)")
        print("[+] (n1,e1,c1,n2,e2,c2(can skip))\n")
        choose1 = input("Enter number  (1,2,...): ")
        if choose1 == "2" : 
            n = int(input("[+] Enter modulus : "))
            c = int(input("[+] Enter ciphertext : "))
            e = int(input("[+] Enter public key : "))
            x,y = factor(n)
            if x =="P" : 
                Nprime(c,e,n)
            elif x == "FF": 
                if len(y) >= 2 and y[0] == y[1] : 
                        p = isqrt(n)
                        phi = p * (p-1)
                        d = pow(e, -1, phi)
                        m = pow(c, d, n)
                        print(Fore.CYAN+Style.BRIGHT+"[+]"+Style.RESET_ALL+"Flag String:", long_to_bytes(m).decode("utf-8", errors="ignore"))
                        sys.exit()
                if n>c:  
                    normalRsa(n,c,e)
            elif n>c: 
                smallExpnentAttack(c,e)
            elif x =="C" : 
                p,q = bruteforce(n)
                phi = (p-1)*(q-1)
                normalRsa1(n,c,e,phi)
            else: 
                print(Style.BRIGHT+Fore.RED+"[-]"+Style.RESET_ALL+" known")
        elif choose1 == "1" : 
            c = input("[+] Enter ciphertext : ")
            c = helloman(c)
            dp = input("[+] Enter dp : ")
            dp = helloman(dp)
            dq = input("[+] Enter dq : ")
            dq = helloman(dq)
            p = input("[+] Enter p : ")
            p = helloman(p)
            q = input("[+] Enter q : ")
            q = helloman(q)
            CRTRSA(c,dp,dq,p,q)
        elif choose1 == "3" : 
            n = input("[+] Enter modulus : ")
            n = helloman(n)
            c = input("[+] Enter ciphertext : ")
            c = helloman(c)
            e = input("[+] Enter public key : ")
            e = helloman(e)
            p,q = ECM(n)
            phi = 1
            print(p)
            print(q)
            for i in p:
                phi *= (i-1)
            print(phi)
            ell(n,e,c,phi)
        elif choose1 == "4" : 
            asd = input("[+] Do you have factor or modulus f/m ? :")
            if asd == "m" : 
                n = int(input("[+] Enter modulus : "))
            else : 
                p = int(input("[+] Enter first facotr : "))
                q = int(input("[+] Enter second factor : "))
                if isPrime(p) == False : 
                    print(f"[+] p is not prime")
                if isPrime(q) == False : 
                    print(f"[+] p is not prime")
                n = p*q
            e = 65537
            d = int(input("[+] Enter private key : "))
            p ,q = factorizationNgivenD(n,e,d)
            if isPrime(p) == False : 
                print(f"[+] p is not prime")
            if isPrime(q) == False : 
                print(f"[+] p is not prime")
            choose5 = input("[+] Do you want decrypt message y/n??")
            if choose5 == "y" : 
                c = input("[+] Enter ciphertext : ")
                c = helloman(c)
                choose6 = input("[+] Do you have one or more public key  o/m : ") 
                phi = (p-1)*(q-1)
                if choose6 == "o" : 
                    e = int(input("[+] Enter public key : "))
                    normalRsa1(n,c,e,phi)
                else : 
                        liste = []
                        choose7 = int(input("[+] Enter number of public key : "))
                        for i in range(0,choose7) :
                            e = int(input("[+] Enter public key (e) : "))
                            liste.append(e)
                        rsawithe(n,liste,c,phi)
            else : 
                print(f"[+] p is = {p}")
                print(f"[+] q is = {q}")        
        elif choose1 == "5" : 
            n = int(input("[+] Enter modulus : "))
            e1 = int(input("[+] Enter exponent first equation : "))
            a1 = int(input("[+] Enter first number a : "))
            c1 = int(input("[+] Enter ciphertext 1 : "))
            e2 = int(input("[+] Enter exponent second equation : "))
            a2 = int(input("[+] Enter second number a : "))
            c2 = int(input("[+] Enter ciphertext 2 : "))
            p ,q = modularBionmials(e1,e2,c1,c2,n,a1,a2)
            print(f"\n\n[+] p = {p}")
            print(f"\n[+] q = {q}")
        elif choose1 == "6" : 
            n = int(input("[+] Enter modulus : "))
            e = int(input("[+] Enter public key : "))
            c = int(input("[+] Enter ciphertext : "))
            plaintext = wienerAttack(n,e,c)
            print("[+] Message :",plaintext)
        elif choose1 == "7" : 
            nlist = []
            clist = []
            num = int(input("[+] Enter total number of round (must r>=e): "))
            e = int(input("[+] Enter public key : "))
            for i in range(num):
                n = int(input(f"[+] Enter modulus : "))
                c = int(input(f"[+] Enter ciphertext : "))
                nlist.append(n)
                clist.append(c)
            x = hastadattack(nlist,e,clist)
            print(x)
        elif choose1 == "8" : 
            pem_data = input("[+] Enter path : ").strip()
            try : 
                with open(pem_data,"r") as file : 
                    pem_data = file.read()
                key = RSA.import_key(pem_data)
                if key.has_private():
                    print("[+] Type: Private Key")
                    print(f"[+] Modulus (n): {key.n}")
                    print(f"[+] Public Exponent (e): {key.e}")
                    print(f"[+] Private Exponent (d): {key.d}")
                    print(f"[+] Prime 1 (p): {key.p}")
                    print(f"[+] Prime 2 (q): {key.q}")
                else:
                    print("[+] Type: Public Key")
                    print(f"[+] Modulus (n): {key.n}")
                    print(f"[+] Public Exponent (e): {key.e}")
                    print("[+] Private components (d, p, q) are NOT available in this key.")
            except Exception : 
                print("[+]wrong path")
        elif choose1 == "9" : 
            pem_data = input("[+] Enter path : ").strip()
            with open(pem_data, "rb") as f:
                der_data = f.read()
            cert = x509.load_der_x509_certificate(der_data)
            pub_key = cert.public_key()
            pub_numbers = pub_key.public_numbers()
            n = pub_numbers.n
            e = pub_numbers.e
            print("[+] Modulus (n):", n)
            print("\n[+] Exponent (e):", e)
        elif choose1 == "10" :
            n1 = helloman(input("[+] Enter n1 : "))
            e1 = helloman(input("[+] Enter e1 : "))
            c1 = helloman(input("[+] Enter c1 : "))
            n2 = helloman(input("[+] Enter n2 : "))
            e2 = helloman(input("[+] Enter e2 : "))
            c2_raw = input("[+] Enter c2 (press Enter to skip) : ").strip()
            c2 = helloman(c2_raw) if c2_raw else None
            solveTwoKeys(n1, e1, c1, n2, e2, c2)

except Exception : 
    print("[+] Exiting ...")
