"""Conquistas do Santuário do Geodo (1.9.10), no formato do Minecraft 26.3. Também corrige 'Santuário do Geodo'
(a condição de lugar usa a chave 'minecraft:location')."""
import json, os
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ADV = os.path.join(RAIZ, 'src/main/resources/data/amethystguardian/advancement/ametista')
NS = 'amethystguardian'
def disp(icone, nome, frame='task', oculta=False):
    return {'icon': {'id': icone}, 'title': {'translate': 'advancements.%s.%s.title' % (NS, nome)},
            'description': {'translate': 'advancements.%s.%s.description' % (NS, nome)},
            'frame': frame, 'show_toast': True, 'announce_to_chat': True, 'hidden': oculta}
def matou(tipo, projetil=False):
    c = {'entity': {'type': 'minecraft:entity_properties', 'entity': 'this', 'predicate': {'minecraft:entity_type': NS + ':' + tipo}}}
    if projetil: c['killing_blow'] = {'tags': [{'expected': True, 'id': '#minecraft:is_projectile'}]}
    return {'trigger': 'minecraft:player_killed_entity', 'conditions': c}
def saque(tabela): return {'trigger': 'minecraft:player_generates_container_loot', 'conditions': {'loot_tables': NS + ':chests/' + tabela}}
def grava(nome, d):
    json.dump(d, open(os.path.join(ADV, nome + '.json'), 'w'), indent=2, ensure_ascii=False)

# corrige a existente
grava('sanctuary_found', {'parent': NS + ':ametista/geode_seal', 'display': disp('minecraft:amethyst_cluster', 'sanctuary_found', 'goal'),
    'criteria': {'found': {'trigger': 'minecraft:location', 'conditions': {'player': {'type': 'minecraft:entity_properties', 'entity': 'this',
        'predicate': {'minecraft:location': {'structures': NS + ':geode_sanctuary'}}}}}}})
grava('sanctuary_compass', {'parent': NS + ':ametista/geode_seal', 'display': disp(NS + ':sanctuary_compass', 'sanctuary_compass'),
    'criteria': {'tem': {'trigger': 'minecraft:inventory_changed', 'conditions': {'items': [{'items': NS + ':sanctuary_compass'}]}}}})
grava('sanctuary_loot', {'parent': NS + ':ametista/sanctuary_found', 'display': disp('minecraft:chest', 'sanctuary_loot', 'goal'),
    'criteria': {'a': saque('geode_sanctuary_a'), 'b': saque('geode_sanctuary_b'), 'c': saque('geode_sanctuary_c')},
    'requirements': [['a'], ['b'], ['c']]})
grava('sanctuary_treasury', {'parent': NS + ':ametista/sanctuary_found', 'display': disp('minecraft:gold_block', 'sanctuary_treasury'),
    'criteria': {'b': saque('geode_sanctuary_treasury_b'), 'c': saque('geode_sanctuary_treasury_c'), 'velho': saque('geode_sanctuary_treasury')},
    'requirements': [['b', 'c', 'velho']]})
grava('sanctuary_mite', {'parent': NS + ':ametista/sanctuary_found', 'display': disp(NS + ':amethyst_mite_spawn_egg', 'sanctuary_mite'),
    'criteria': {'k': matou('amethyst_mite')}})
grava('sanctuary_sentinel', {'parent': NS + ':ametista/sanctuary_found', 'display': disp(NS + ':phantom_sentinel_spawn_egg', 'sanctuary_sentinel'),
    'criteria': {'k': matou('phantom_sentinel', projetil=True)}})
grava('sanctuary_guardian', {'parent': NS + ':ametista/sanctuary_found', 'display': disp(NS + ':geode_golem_spawn_egg', 'sanctuary_guardian', 'goal'),
    'criteria': {'k': matou('geode_golem')}})
grava('sanctuary_hunter', {'parent': NS + ':ametista/sanctuary_guardian', 'display': disp(NS + ':amethyst_skeleton_spawn_egg', 'sanctuary_hunter', 'challenge'),
    'criteria': {t: matou(t) for t in ('amethyst_skeleton', 'crystal_spider', 'phantom_sentinel', 'geode_golem', 'amethyst_mite')},
    'requirements': [[t] for t in ('amethyst_skeleton', 'crystal_spider', 'phantom_sentinel', 'geode_golem', 'amethyst_mite')],
    'rewards': {'experience': 150}})
TXT = {
 'sanctuary_compass': (('Agulha de Cristal', 'Fabrique uma Bússola do Santuário'), ('Crystal Needle', 'Craft a Sanctuary Compass')),
 'sanctuary_loot': (('Três Andares de Tesouro', 'Saqueie baús dos três andares de um Santuário do Geodo'), ('Three Floors of Treasure', 'Loot chests on all three floors of a Geode Sanctuary')),
 'sanctuary_treasury': (('Cofre do Geodo', 'Abra o baú de uma tesouraria do Santuário'), ('Geode Vault', 'Open a Sanctuary treasury chest')),
 'sanctuary_mite': (('Fora, Traças!', 'Derrote uma Traça de Ametista'), ('Shoo, Mites!', 'Defeat an Amethyst Mite')),
 'sanctuary_sentinel': (('Pegue o Fantasma', 'Derrote uma Sentinela Fantasma com um projétil'), ('Ghost Shot', 'Defeat a Phantom Sentinel with a projectile')),
 'sanctuary_guardian': (('Sob o Martelo', 'Derrote um Guardião de Geodo'), ('Under the Hammer', 'Defeat a Geode Guardian')),
 'sanctuary_hunter': (('Caçador do Santuário', 'Derrote todas as criaturas do Santuário do Geodo'), ('Sanctuary Hunter', 'Defeat every creature of the Geode Sanctuary')),
}
for lang, k in (('pt_br', 0), ('en_us', 1)):
    p = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian/lang/%s.json' % lang)
    d = json.load(open(p, encoding='utf-8'))
    for nome, t in TXT.items():
        d['advancements.%s.%s.title' % (NS, nome)] = t[k][0]; d['advancements.%s.%s.description' % (NS, nome)] = t[k][1]
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2); open(p, 'a').write('\n')
print('conquistas do santuário:', len(TXT))
