from mc_eliece import encode, decode

def menu():

    while True:
        action = str(input("Выберите действие:\n 1 - Кодирование сообщения\n 2 - Декодирование сообщения\n 3 - Остановить программу\n Ваш выбор: "))

        if action == '1':
            file_name = str(input("Введите название файла с текстом для кодирования: "))
            
        encoded_text, S, H, P = encode(file_name)

        if action == '2':
            decode(encoded_text, S, H, P)
            

        if action == '3':
            break    
menu()