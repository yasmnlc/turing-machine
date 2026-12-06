from leitura import preparar

instrucoes, estados, alfabeto, fita = preparar("exemplos/inversor.txt", ["0110"])

print("Instruções:")
for chave, valor in instrucoes.items():
    print(f"  {chave} -> {valor}")

print("Estados:", sorted(estados))
print("Alfabeto:", sorted(alfabeto))
print("Fita inicial:", fita)
