# Etapa: animações e retorno após morte

- Ciclo de caminhada quadrúpede reforçado com alternância diagonal das quatro patas.
- Movimento respiratório do corpo, cabeça, cauda e pulsação do núcleo durante repouso.
- Corpo, cabeça e cauda acompanham o ciclo de caminhada; voo recebe balanço adicional.
- Evento AFTER_RESPAWN procura o Guardião vinculado, se estiver carregado e até 256 blocos do ponto de renascimento na mesma dimensão, e o traz ao lado do jogador.

Limitações desta etapa: piscar dos olhos requer adicionar geometria/ossos de pálpebras ao modelo; ainda não foi implementado para não cobrir os olhos com cubos mal posicionados. O retorno automático nesta versão encontra entidades carregadas na mesma dimensão e próximas ao renascimento; recuperar entidade descarregada ou em outra dimensão exige uma etapa adicional com persistência/teleporte entre dimensões.
