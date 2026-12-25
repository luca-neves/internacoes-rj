-- Uma linha por internação, tipada, com o motivo de cada exclusão escrito na própria linha.
-- Nada é apagado: o painel mostra quantas internações cada regra tira da conta.
create or replace table internacao as
with tipada as (
    select
        ID_EVENTO_ATENCAO_SAUDE                                   as id_evento,
        strptime(ANO_MES_EVENTO || '-01', '%Y-%m-%d')::date       as mes,
        coalesce(CD_MUNICIPIO_PRESTADOR, '000000')                as cod_municipio,
        coalesce(nullif(left(CID_1, 3), ''), 'N/I')               as cid3,
        -- a ANS escreve com maiúscula em toda palavra; "Seguradora Especializada Em Saúde" vira "Seguradora" para caber nos gráficos
        case NM_MODALIDADE when 'Medicina De Grupo' then 'Medicina de grupo' when 'Cooperativa Médica' then 'Cooperativa médica'
            when 'Seguradora Especializada Em Saúde' then 'Seguradora' else NM_MODALIDADE end as modalidade,
        PORTE                                                     as porte,
        coalesce(FAIXA_ETARIA, 'Não informada')                   as faixa_etaria,
        coalesce(SEXO, 'Não informado')                           as sexo,
        coalesce(try_cast(CD_REGIME_INTERNACAO as int), 0)        as cod_regime,
        coalesce(try_cast(CD_TIPO_INTERNACAO as int), 0)          as cod_tipo,
        coalesce(try_cast(CD_CARATER_ATENDIMENTO as int), 0)      as cod_carater,
        coalesce(try_cast(CD_MOTIVO_SAIDA as int), 0)             as cod_motivo,
        try_cast(TEMPO_DE_PERMANENCIA as int)                     as dias,
        try_cast(replace(QT_DIARIA_UTI, ',', '.') as double)      as dias_uti,
        try_cast(replace(VL_EVENTO_INFORMADO, ',', '.') as decimal(18, 2)) as informado,
        try_cast(replace(VL_EVENTO_PAGO, ',', '.') as decimal(18, 2))      as pago,
        try_cast(replace(VL_EVENTO_GLOSA, ',', '.') as decimal(18, 2))     as glosa,
        LG_VALOR_PREESTABELECIDO = '1'                            as preestabelecido
    from bruto
)
select
    *,
    -- Valor: a ANS publica sem limpeza. Contas com o cobrado ~1.000 vezes maior que o pago
    -- levavam a glosa de out/2025 a 97%; o corte de 100 vezes está justificado em docs/metodologia.md.
    case
        when informado is null or pago is null or glosa is null then 'Valor ausente'
        when preestabelecido then 'Contrato de valor fixo'
        when pago > 1 and informado / pago > 100 then 'Cobrado acima de 100x o pago'
        when pago <= 1 and informado > 1000000 then 'Acima de R$ 1 milhão sem pagamento'
        else 'Válido'
    end as situacao_valor,
    -- Permanência: só saída de hospital conta. Conta parcial (paciente segue internado) e
    -- internação domiciliar têm outra duração e distorceriam a média.
    case
        when cod_regime = 0 then 'Regime não informado'
        when cod_regime <> 1 then 'Hospital-dia ou domiciliar'
        when cod_motivo = 0 then 'Motivo de saída não informado'
        when cod_motivo between 21 and 28 then 'Paciente seguiu internado'
        when cod_motivo = 51 then 'Encerramento administrativo'
        when cod_motivo not in (select codigo from termo where tabela = 'motivo_saida') then 'Motivo fora da tabela'
        when dias is null or dias < 1 then 'Permanência não calculada'
        when dias > 365 then 'Permanência acima de um ano'
        else 'Válida'
    end as situacao_permanencia
from tipada;
