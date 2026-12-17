# Etapa funcional — comandos e progressão

## Implementado nesta etapa
- Os botões Seguir / proteger e Ficar enviam comandos C2S para o servidor.
- O servidor valida que o Guardião pertence ao jogador e está a até 12 blocos.
- O modo Ficar desativa o objetivo de acompanhamento; Seguir / proteger reativa.
- O Guardião ganha 25 XP quando derrota um alvo que estava combatendo em defesa do dono ou por ataque iniciado pelo dono.
- Atributos crescem automaticamente por nível e são reaplicados ao carregar o Guardião:
  - Vida máxima: +4 por nível (nível 1 = 32).
  - Ataque: +0,5 por nível (nível 1 = 4).
  - Armadura: +0,5 a cada 2 níveis (nível 1 = 0).
  - Velocidade de voo: +0,02 por nível (nível 1 = 1,80).
  - Velocidade de movimento: +0,005 por nível (nível 1 = 0,28).
- A tela Companheiro renderiza o modelo 3D real do Guardião no quadro de pré-visualização, em vez do símbolo de estrela.
- XP e nível são persistidos nos dados da entidade.
- Níveis de mochila: nível 1 = 2 slots; nível 2 = 3; nível 5 = 5; nível 10 = 9.
- A tela mostra nível, XP e os espaços desbloqueados.

## Ainda não implementado
- A transferência real de itens entre inventário pessoal e mochila do Guardião.
- O armazenamento real dos itens nos slots.
- Slots de equipamento e upgrades de equipamento.
- Habilidades desbloqueáveis por nível.

## Compilação
No Windows, na pasta do projeto:

```powershell
.\\gradlew.bat build
```

Requer Java 25. O pacote foi inspecionado e atualizado. A compilação e o teste dentro do Minecraft ainda precisam ser executados em ambiente com JDK 25.
