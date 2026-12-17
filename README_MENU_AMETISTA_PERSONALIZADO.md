# Atualizações do menu Amethyst Guardian

## Interface do companheiro
- O texto "Vinculado" foi removido da área de visualização.
- O nome exibido no quadro passa a usar o nome personalizado da entidade; o botão ✎ abre a edição (até 32 caracteres).
- O nome é enviado ao servidor por payload e salvo junto aos dados normais da entidade.
- As barras de vida e XP agora têm preenchimento em camadas, cristais facetados e um brilho animado, simulando um geodo de ametista crescendo conforme o progresso.
- A prévia 3D muda suavemente a orientação enquanto o menu está aberto.

## Mochila
- Adicionado o botão "← Voltar" no canto superior direito para retornar diretamente ao menu do companheiro.
- A prévia 3D acompanha o movimento de rotação enquanto a mochila está aberta.

## Teste
Execute `gradlew.bat build` no Windows usando o JDK exigido pelo projeto (Java 25) e com acesso aos repositórios necessários.
