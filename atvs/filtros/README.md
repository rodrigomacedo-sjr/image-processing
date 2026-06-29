PDI - Filtros Espaciais de Suavização

Lógica no `filtros.py`:
A) Injeção de ruído na imagem base. Sal e Pimenta usa random normal pra setar 0 ou 255. Gaussiano soma uma distribuição normal em cima do array
B) Tratamento de borda manual com `np.pad`. Opção de preencher com zeros (zero padding) ou repetir as extremidades (replicate) pra máscara não estourar o limite da imagem.
C) Convolução no braço (sem cv2.filter2D): loops passando a janela n x n na imagem. Pra filtros lineares (Média, Gaussiano), faz o sum da janela multiplicada pelo kernel
D) Pra filtros não-lineares (Mediana, Moda), extrai a vizinhança, ordena os valores e pega o alvo.
E) Filtros adaptativos: Média com limiar calcula a diferença absoluta pro pixel central antes de aplicar. K-vizinhos ordena as diferenças de amplitude e tira a média só dos mais próximos.
