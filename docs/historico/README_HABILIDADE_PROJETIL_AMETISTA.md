# Habilidade: Projétil de Ametista

- Ativação automática somente quando o Guardião está no modo Seguir e Proteger.
- Seleção de alvo respeita as metas vanilla OwnerHurtByTargetGoal (prioridade 1) e OwnerHurtTargetGoal (prioridade 2): primeiro ameaça que feriu o dono; depois alvo atacado pelo dono.
- Preparação de 18 ticks, com animação GeckoLib `magic_attack` e partículas sincronizadas pelo servidor.
- Alcance de 3 a 20 blocos e exigência de linha de visão.
- Recarga de 50 ticks (2,5 s).
- Dano por nível: 6 no nível 1, crescendo 0,12 por nível, limitado a 18.
- Projétil sem gravidade, velocidade 1,48, pequena imprecisão, rastro, partículas e som de impacto.
- Não causa dano ao Guardião, ao proprietário ou a aliados.
- O ataque corpo a corpo continua disponível a curta distância.

A habilidade usa as entidades e partículas já registradas no projeto.
