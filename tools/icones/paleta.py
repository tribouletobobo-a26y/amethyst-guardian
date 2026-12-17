# Paletas no estilo vanilla: cada material tem uma rampa de 5 tons (0 = contorno escuro ... 4 = brilho).
def hx(h):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

def rampa(*cores): return [hx(c) for c in cores]

AMETISTA   = rampa('#3b1f66', '#5f3aa0', '#8e62d6', '#b98df2', '#ead6ff')   # fragmento de ametista vanilla
AMETISTA_E = rampa('#2a1550', '#4a2a85', '#6f45b8', '#9a6be0', '#c9a6ff')   # ametista escura
PRISMA     = rampa('#5a2d72', '#a8559f', '#e08acb', '#f7c3e6', '#ffffff')
CIANO      = rampa('#1b4f5c', '#2f8c9c', '#5fd0dc', '#a6f1f5', '#ffffff')
ABISSO     = rampa('#120e19', '#241d30', '#372e45', '#4f4560', '#6d6182')   # ardósia funda
OURO       = rampa('#5c3b05', '#a8700c', '#e3a81e', '#f9d64a', '#fff4b0')
FERRO      = rampa('#353535', '#5e5e5e', '#9a9a9a', '#cfcfcf', '#ffffff')
CALCITA    = rampa('#6d6a66', '#a19d97', '#cfccc5', '#ebe9e3', '#ffffff')
MADEIRA    = rampa('#2e2009', '#493615', '#684e1e', '#896727', '#a5823c')   # graveto vanilla
COURO      = rampa('#2c1608', '#4f2a12', '#7a4421', '#9e5e31', '#bf7c48')
SEDA       = rampa('#07050b', '#141019', '#221b2c', '#352b45', '#4c3f63')
LAPIS      = rampa('#0d1f5c', '#1d3a9e', '#2f5fd6', '#5a8cf0', '#a9c6ff')
VERMELHO   = rampa('#4a0d14', '#7d1520', '#b8242f', '#e34a4f', '#ff9a90')
VERDE      = rampa('#103d14', '#1f6a24', '#36a03a', '#6fd06a', '#b8f5a8')
PENA       = rampa('#6e6e6e', '#a8a8a8', '#d6d6d6', '#efefef', '#ffffff')
FOGO       = rampa('#5a1a6e', '#9a33c9', '#d36cff', '#f0b3ff', '#ffffff')    # chama roxa
