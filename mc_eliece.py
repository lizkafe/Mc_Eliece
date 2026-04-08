import numpy as np
import galois

def from_bits_to_byte(bits):
    for i in range (len(bits)):
        bits[i] = str(bits[i])

    str_of_bits = ''.join(bits)
    byte = int(str_of_bits, 2)
    return byte 

def mod_inverse(matrix):
    GF2 = galois.GF(2)
    matrix = GF2(matrix)

    inv_matrix = np.array(np.linalg.inv(matrix), dtype=int)

    return inv_matrix

def remove_padding_data(decoded_text):

    for i in range(len(decoded_text) - 1, -1, -1):
        if decoded_text[i] == 1:
            cut_index = i
            break

    return decoded_text[:cut_index] 

def bf_decoder(message, H):
    # вычисляем синдром s= message*H_T и умножаю на проверочную матрицу еще раз,
    #  чтобы получить последоваательность альфа, выбираю позицию в последовательности, на которой находится максимальная альфа
    #  и инвертирую бит, стоящий на этой позиции в кодовом слове 
    message_T = message.T
    s = np.dot(H, message_T) % 2
    while np.all(s == 0) == False:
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

    return message[:500]

def encode(file_name):
    k = 500
    n = 1000
    r = n - k
    p = r
    w = 10
    GF2 = galois.GF(2)

    with open(file_name, 'rb') as file:
            text = list(file.read())
    
    bin_mess_arr = []
    for byte in text:
        bits = bin(byte)[2:].zfill(8)
        for bit in bits:
            bin_mess_arr.append(int(bit))  

# невырожденная матрица k*k S
    while True:
        S = np.random.randint(2, size = (k, k))
        S_gf = GF2(S)
        try:
            inv = np.linalg.inv(S_gf)
            break
        except np.linalg.LinAlgError:  
            continue
        
# порождающая матрица кода G0 через проверочную матрицу H
    start_H = np.zeros(n, dtype=int)
    start_H[:w] = 1
    while True:
        np.random.shuffle(start_H)
        H = [start_H.tolist()]
        for i in range (1, r):
            new_row = H[i-1][-1:] + H[i-1][:-1]
            H.append(new_row)
        H = np.array(H)
        H0 = H[:, :p]
        H1 = H[:, p:]
        H1_gf = GF2(H1)
        try:
            inv = np.linalg.inv(H1_gf)
            break
        except np.linalg.LinAlgError:  
            continue            

    inv_H1 = mod_inverse(H1)
    right_G0_matr_T = np.dot(inv_H1, H0) % 2
    right_G0_matr = right_G0_matr_T.T
    
    G0 = np.eye(k, dtype=int)
    G0 = np.concatenate((G0, right_G0_matr), axis=1)

# матрица перестановки P
    P_first = np.eye(n, dtype=int)
    np.random.shuffle(P_first)
    P_T = P_first.T
    np.random.shuffle(P_T)
    P = P_T.T

# матрица G
    G = (np.dot(np.dot(S, G0), P)) % 2

# нахождение минимального расстояния d кода C0
    #нужно пройтись по всем строкам G0 и найти минимальный вес
    min_weight = 0
    cur_weight = 0
    for row in G0:
        for number in row:
            if number == 1:
                cur_weight += 1
        if min_weight > 0 and min_weight < cur_weight:
            cur_weight = 0
            continue
        else:
            min_weight = cur_weight
            cur_weight = 0        

    #нужно пройтись по всем парам строк и найти минимальное расстояние между всеми парами
    min_distance = float('inf')
    for i in range(k):
        for j in range(i + 1, k):
            dist = np.sum(G0[i] != G0[j])
            if dist < min_distance:
                min_distance = dist

    d = min(min_weight, min_distance) 
    t = 15


# генерация случайного вектора-ошибки веса t длины n
    start_e = np.zeros(n, dtype=int)
    start_e[:t] = 1
    np.random.shuffle(start_e)
    e = np.array(start_e)
          
# разбить сообщение на блоки длины k
    encoded_text = []
    bin_mess_arr.append(int(1))
    while len(bin_mess_arr) % k != 0:
        bin_mess_arr.append(int(0))

    for i in range (0, len(bin_mess_arr), k):
        x = np.array(bin_mess_arr[i:(i+k)])
        y = (np.dot(x, G) + e) % 2
        encoded_text += y.tolist()

    encoded_text_str = []
    for bit in encoded_text:
        encoded_text_str.append(str(bit))
    
    encoded_text_bytes = []
    for i in range(0, len(encoded_text_str), 8):
        string = ''.join(encoded_text_str[i:(i+8)])
        encoded_text_bytes.append(int(string, 2))

    with open('encoded.png','wb') as file_write:
            file_write.write(bytes(encoded_text_bytes))

    print("Сообщение успешно закодировано!")

    return encoded_text, S, H, P

def decode(encoded_text, S, H, P):
    n = 1000

    #обратные матрицы S, P
    inv_P = np.array(mod_inverse(P), dtype=int)
    inv_S = np.array(mod_inverse(S), dtype=int)

    decoded_text = []
    # умножаем каждый блок сообщения длины n на обратную матрицу P**(-1), прогоняем через декодер и умножаем на обратную матрицу S**(-1)
    for i in range (0, len(encoded_text), n):
        encoded_text[i:(i+n)] = np.dot(encoded_text[i:(i+n)], inv_P) % 2
        decoded_text_el = bf_decoder(np.array(encoded_text[i:(i+n)]), H)
        decoded_text_el = np.dot(decoded_text_el, inv_S) % 2
        decoded_text += decoded_text_el.tolist()

    for i in range(len(decoded_text)):
        decoded_text[i] = int(decoded_text[i])
    decoded_text = remove_padding_data(decoded_text)

    decoded_bytes = []
    for i in range(0, len(decoded_text), 8):
        byte = from_bits_to_byte(list(decoded_text[i:(i+8)]))
        decoded_bytes.append(byte)
    
    with open('decoded.txt', 'w', encoding = 'utf-8') as file_write:
        file_write.write((bytes(decoded_bytes)).decode('utf-8'))

    print("Текст успешно декодирован!")    

    return decoded_bytes


file_name = 'file.txt'
encoded_text, S, H, P = encode(file_name)
decode(encoded_text, S, H, P)

