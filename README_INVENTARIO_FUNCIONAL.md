# Inventário funcional do Amethyst Guardian

Esta etapa conecta a mochila persistente da entidade a um menu de contêiner sincronizado pelo servidor.

## Como usar
1. Entre no mundo com o Amethyst Guardian domesticado por você.
2. Abra o painel do Guardian com `U`.
3. Entre na aba `Inventário`.
4. Clique em `Abrir mochila / transferir itens`.
5. Use clique normal para pegar/soltar pilhas e `Shift + clique` para transferência rápida.

## Capacidade
- Nível 1: 2 espaços.
- Nível 2: 3 espaços.
- Nível 5: 5 espaços.
- Nível 10: 9 espaços.

Os espaços bloqueados não aceitam retirada nem depósito. O menu só abre para o dono e exige proximidade. O armazenamento usa o inventário persistente da entidade; as operações de slot são processadas pelo menu do servidor e sincronizadas pelo protocolo vanilla.

## Observação de teste
O código foi integrado ao projeto e o ZIP foi verificado. A compilação não pôde ser executada neste ambiente porque o Gradle 9.8.0 não pôde ser baixado (sem conexão DNS para services.gradle.org) e o ambiente só possui Java 21, enquanto o projeto exige Java 25. Compile no Windows com JDK 25 usando `.[gradlew.bat build`.
