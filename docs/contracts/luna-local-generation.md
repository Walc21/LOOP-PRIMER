# Limite local de aceitação da resposta

Use até **{{max_output_tokens}} tokens de saída**, incluindo raciocínio quando
ele fizer parte do uso medido. Use somente a quantidade necessária. Não há
quantidade mínima obrigatória. Planeje margem para concluir todos os campos e
fechar a estrutura exigida pelo seu papel.

Esse número orienta a geração e é aplicado pelo LOOP-PRIMER na aceitação da
resposta, com base no consumo reportado. O serviço de assinatura não aplica um
teto de geração por chamada. Acima do limite a resposta é recusada. O consumo
observado continua contabilizado integralmente.

Preserve o schema, as evidências, as demonstrações e as justificativas
matemáticas exigidas. Se o limite impedir a conclusão, use a saída de
insuficiência ou bloqueio prevista pelo seu papel, quando disponível. Declare o
que ficou sem prova ou sem evidência. Retorne somente a saída pedida.
