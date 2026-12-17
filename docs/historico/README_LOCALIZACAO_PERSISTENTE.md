# Localização persistente do Amethyst Guardian

Esta etapa grava automaticamente a última posição conhecida do Guardian a cada 40 ticks (aproximadamente 2 segundos), no arquivo `data/amethystguardian_locations.properties` dentro da pasta do mundo.

Ao pressionar U:
- se o Guardian estiver próximo, o menu continua abrindo;
- se estiver carregado, mas distante, o chat mostra a posição atual;
- se não estiver carregado, o cliente solicita ao servidor a última posição persistida.

A posição exibida quando a entidade está descarregada é a última posição registrada e pode estar desatualizada. O sistema identifica o dono pelo UUID e não depende do chunk permanecer carregado.

Observação: a compilação não pôde ser executada neste ambiente porque o Gradle 9.8.0 precisaria ser baixado de `services.gradle.org`, sem acesso de rede disponível. Execute `./gradlew.bat build` no Windows com Java 25 para validar no ambiente do projeto.
