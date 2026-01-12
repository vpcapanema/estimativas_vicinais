"""
Processamento de vicinais - Versão MELHORADA
Filtros:
1. Apenas highway IN ('unclassified', 'track', 'road')
2. Sem ref (sem sigla de rodovia)
3. Excluir sobreposição com DER-SP (buffer 200m)
4. Comprimento >= 200m
NÃO exclui áreas urbanas
"""

from sqlalchemy import create_engine, text
import time

# Conexão
engine = create_engine('postgresql://postgres:postgis@localhost:5432/estradas_vicinais')
conn = engine.connect()

print("=" * 80)
print("PROCESSAMENTO DE VICINAIS - VERSÃO MELHORADA")
print("=" * 80)
print("\nFiltros aplicados:")
print("  1. highway IN ('unclassified', 'track', 'road')")
print("  2. ref IS NULL (sem sigla de rodovia)")
print("  3. Excluir sobreposição com DER-SP (buffer 200m)")
print("  4. Comprimento >= 200m")
print("  5. SEM filtro de área urbana")
print("=" * 80)

try:
    # 1. Dropar tabelas antigas
    print("\n[1/5] Limpando tabelas antigas...")
    conn.execute(text("DROP TABLE IF EXISTS vicinais_melhorado CASCADE"))
    conn.commit()
    print("  ✓ Tabelas antigas removidas")
    
    # 2. Criar buffer DER-SP (200m) se não existir
    print("\n[2/5] Criando buffer DER-SP (200m)...")
    conn.execute(text("""
        DROP TABLE IF EXISTS buffer_der_200m;
        
        CREATE TABLE buffer_der_200m AS
        SELECT 
            ST_Union(ST_Buffer(geometry::geography, 200)::geometry) as geometry
        FROM malha_rodoviaria_der_sp;
        
        CREATE INDEX idx_buffer_der_200m_geom ON buffer_der_200m USING GIST(geometry);
    """))
    conn.commit()
    print("  ✓ Buffer DER-SP criado")
    
    # 3. Verificar dados disponíveis
    print("\n[3/5] Verificando dados...")
    result = conn.execute(text("""
        SELECT 
            COUNT(*) as total,
            COUNT(*) FILTER (WHERE highway IN ('unclassified', 'track', 'road')) as vicinais_tipo,
            COUNT(*) FILTER (WHERE highway IN ('unclassified', 'track', 'road') AND ref IS NULL) as sem_ref,
            COUNT(*) FILTER (WHERE highway IN ('unclassified', 'track', 'road') AND ref IS NULL 
                            AND ST_Length(geometry::geography) >= 200) as comprimento_ok
        FROM planet_osm_roads
        WHERE ST_Intersects(
            geometry,
            (SELECT ST_Union(geometry) FROM municipios_sp)
        )
    """))
    stats = result.fetchone()
    print(f"  Total no SP: {stats[0]:,}")
    print(f"  Tipo vicinal: {stats[1]:,}")
    print(f"  Sem ref: {stats[2]:,}")
    print(f"  >= 200m: {stats[3]:,}")
    
    # 4. Processar vicinais
    print("\n[4/5] Processando vicinais (pode demorar ~5 min)...")
    inicio = time.time()
    
    conn.execute(text("""
        CREATE TABLE vicinais_melhorado AS
        SELECT 
            r.osm_id,
            r.name as nome_via,
            r.ref,
            r.highway as tipo_osm,
            r.surface as pavimento,
            r.service,
            r.oneway,
            r.lanes,
            r.maxspeed,
            ST_Length(r.geometry::geography) as comprimento_m,
            m."CD_MUN"::text as codigo_ibge,
            m."NM_MUN" as municipio,
            'filtro_tipo_highway_der' as metodo,
            r.geometry
        FROM planet_osm_roads r
        JOIN municipios_sp m ON ST_Intersects(r.geometry, m.geometry)
        WHERE 
            r.highway IN ('unclassified', 'track', 'road')
            AND r.ref IS NULL
            AND ST_Length(r.geometry::geography) >= 200
            AND NOT EXISTS (
                SELECT 1 FROM buffer_der_200m b
                WHERE ST_Intersects(r.geometry, b.geometry)
            );
        
        CREATE INDEX idx_vicinais_melhorado_geom ON vicinais_melhorado USING GIST(geometry);
        CREATE INDEX idx_vicinais_melhorado_mun ON vicinais_melhorado(municipio);
    """))
    conn.commit()
    
    tempo = time.time() - inicio
    print(f"  ✓ Processamento concluído em {tempo/60:.1f} minutos")
    
    # 5. Estatísticas finais
    print("\n[5/5] Estatísticas finais...")
    result = conn.execute(text("""
        SELECT 
            COUNT(*) as total,
            SUM(comprimento_m)/1000 as km_total,
            AVG(comprimento_m)/1000 as km_medio,
            COUNT(DISTINCT municipio) as municipios
        FROM vicinais_melhorado
    """))
    stats = result.fetchone()
    
    print(f"\n  Total de vicinais: {stats[0]:,}")
    print(f"  Extensão total: {stats[1]:,.1f} km")
    print(f"  Comprimento médio: {stats[2]:,.2f} km")
    print(f"  Municípios: {stats[3]:,}")
    
    # Top 10 municípios
    print("\n  Top 10 municípios:")
    result = conn.execute(text("""
        SELECT 
            municipio,
            COUNT(*) as segmentos,
            SUM(comprimento_m)/1000 as km
        FROM vicinais_melhorado
        GROUP BY municipio
        ORDER BY km DESC
        LIMIT 10
    """))
    for i, row in enumerate(result.fetchall(), 1):
        print(f"    {i:2}. {row[0]:30} {row[1]:>6,} segmentos - {row[2]:>8,.1f} km")
    
    # Distribuição por tipo
    print("\n  Distribuição por tipo:")
    result = conn.execute(text("""
        SELECT 
            tipo_osm,
            COUNT(*) as segmentos,
            SUM(comprimento_m)/1000 as km
        FROM vicinais_melhorado
        GROUP BY tipo_osm
        ORDER BY segmentos DESC
    """))
    for row in result.fetchall():
        pct = row[1]/stats[0]*100
        print(f"    {row[0]:20} {row[1]:>8,} ({pct:>5.1f}%) - {row[2]:>10,.1f} km")
    
    print("\n" + "=" * 80)
    print("PROCESSAMENTO CONCLUÍDO COM SUCESSO!")
    print("=" * 80)
    print("\nPróximos passos:")
    print("  1. Exportar para GeoPackage:")
    print("     ogr2ogr -f GPKG resultados/vicinais_melhorado.gpkg \\")
    print("             PG:'dbname=estradas_vicinais' vicinais_melhorado")
    print("\n  2. Visualizar no QGIS")
    print("=" * 80)

except Exception as e:
    print(f"\n❌ ERRO: {e}")
    conn.rollback()
    raise
finally:
    conn.close()
