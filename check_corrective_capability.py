import numpy as np
import galois
from mc_eliece import mod_inverse
import random

GF2 = galois.GF(2)
start_H = np.zeros(1000, dtype=int)
start_H[:10] = 1
while True:
    np.random.shuffle(start_H)
    H = [start_H.tolist()]
    for i in range (1, 500):
        new_row = H[i-1][-1:] + H[i-1][:-1]
        H.append(new_row)
    H = np.array(H)
    H0 = H[:, :500]
    H1 = H[:, 500:]
    H1_gf = GF2(H1)
    try:
        inv = np.linalg.inv(H1_gf)
        break
    except np.linalg.LinAlgError:  
            continue
inv_H1 = mod_inverse(H1)
right_G0_matr_T = np.dot(inv_H1, H0) % 2
right_G0_matr = right_G0_matr_T.T
    
G0 = np.eye(500, dtype=int)
G0 = np.concatenate((G0, right_G0_matr), axis=1)    

def generate_random_codeword(G0):
    num_of_1 = random.randint(0, 499)
    k = np.zeros(500, dtype=int)
    k[:num_of_1] = 1
    np.random.shuffle(k)
    rand_codeword = np.dot(k, G0) % 2
    return rand_codeword
     
def bf_decoder(message, H):
    message_T = message.T
    s = np.dot(H, message_T) % 2
    for _ in range (100):
        alfa_row = list(np.dot(s, H))
        max_el = max(alfa_row)
        num_of_max = 0
        for alfa in alfa_row:
            if alfa == max_el:
                num_of_max += 1
        if num_of_max > 1:
            for _ in range(num_of_max):
                bit_for_inv = alfa_row.index(max_el)
                alfa_row[bit_for_inv] = 0
                message[bit_for_inv] = (message[bit_for_inv] + int(1)) % 2
        else:
                bit_for_inv = alfa_row.index(max_el)
                message[bit_for_inv] = (message[bit_for_inv] + int(1)) % 2            
        s = np.dot(H, message_T) % 2

    return message


def calculate_fer(H, G0, t, n_iterations):
    n = 1000 
    errors = 0
    
    for _ in range(n_iterations):
        c = generate_random_codeword(G0)

        start_e = np.zeros(n, dtype=int)
        start_e[:t] = 1
        np.random.shuffle(start_e)
        e = np.array(start_e)
        x = c ^ e  
        decoded = bf_decoder(x, H)
        
        if not np.array_equal(decoded, c):
            errors += 1
    
    return errors / n_iterations
print(calculate_fer(H, G0, 50, n_iterations=10000))
