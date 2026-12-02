from dash import Dash, dcc, html, Input, Output
import pandas as pd
import numpy as np
import plotly.express as px

# ---------------- Datos ----------------
races = pd.read_csv('races.csv', na_values='\\N')
results = pd.read_csv('results.csv', na_values='\\N')
drivers = pd.read_csv('drivers.csv', na_values='\\N')
constructors = pd.read_csv('constructors.csv', na_values='\\N')
circuits = pd.read_csv('circuits.csv', na_values='\\N')
status = pd.read_csv('status.csv', na_values='\\N')

drivers['driver'] = drivers['forename'] + ' ' + drivers['surname']

df = results.merge(races[['raceId', 'year', 'circuitId']], on='raceId')
df = df.merge(drivers[['driverId', 'driver', 'nationality']], on='driverId')
df = df.merge(constructors[['constructorId', 'name']].rename(columns={'name': 'constructor'}), on='constructorId')
df = df.merge(circuits[['circuitId', 'country', 'lat', 'lng']], on='circuitId')
df = df.merge(status, on='statusId')

ganadores = df[df['position'] == 1]

# ---------------- Colores (rojo F1 #E10600, paletadecolores.online) ----------------
ROJO_F1 = '#E10600'
monocromatico = ['#FF9B6D', '#F97C50', '#F15B33', '#E73114', '#CE0502', '#AA0204', '#870104', '#660000']
complementario = ['#E10600', '#00DBE1']
analogo = ['#E10600', '#E17700', '#E1006A']
triadico_gama = ['#E10600', '#DA5A00', '#C58800', '#A0B000', '#61D100', '#00D756', '#00BCBF', '#009BFF', '#0070FF', '#0600E1']

# ---------------- Gráficas ----------------
# 1
carreras = races.groupby('year').size().reset_index(name='carreras')
fig1 = px.line(carreras, x='year', y='carreras', markers=True,
               title='Número de carreras por temporada',
               color_discrete_sequence=[ROJO_F1])
fig1.add_annotation(x=2024, y=24, text='24 carreras en 2024', showarrow=True)

# 2
top_pilotos = ganadores['driver'].value_counts().head(10).reset_index()
top_pilotos.columns = ['driver', 'victorias']
fig2 = px.bar(top_pilotos, x='victorias', y='driver', orientation='h',
              color='victorias', color_continuous_scale=monocromatico,
              title='Top 10 pilotos con más victorias')
fig2.update_layout(yaxis={'categoryorder': 'total ascending'})

# 3
top_escuderias = ganadores['constructor'].value_counts().head(10).reset_index()
top_escuderias.columns = ['constructor', 'victorias']
top_escuderias['color'] = np.where(top_escuderias['constructor'] == 'Ferrari', 'Ferrari', 'Otras')
fig3 = px.bar(top_escuderias, x='constructor', y='victorias', color='color',
              color_discrete_map={'Ferrari': ROJO_F1, 'Otras': 'lightgray'},
              title='Top 10 escuderías con más victorias')
fig3.add_annotation(x='Ferrari', y=top_escuderias['victorias'].max(),
                    text='La más ganadora', showarrow=True)

# 4
mapa = races.groupby('circuitId').size().reset_index(name='carreras')
mapa = mapa.merge(circuits, on='circuitId')
fig4 = px.scatter_geo(mapa, lat='lat', lon='lng', size='carreras',
                      hover_name='name', hover_data=['country', 'carreras'],
                      color='carreras', color_continuous_scale=monocromatico,
                      title='Circuitos de F1 en el mundo')

# 5
fig5 = px.histogram(ganadores, x='grid', marginal='rug',
                    color_discrete_sequence=[ROJO_F1],
                    title='¿Desde qué posición salen los ganadores?')
fig5.add_annotation(x=1, y=ganadores['grid'].value_counts().max(),
                    text='La pole gana más', showarrow=True)

# 6
equipos = ['Ferrari', 'McLaren', 'Mercedes', 'Red Bull']
puntos = df[(df['constructor'].isin(equipos)) & (df['year'] >= 2000)]
puntos = puntos.groupby(['year', 'constructor'])['points'].sum().reset_index()
fig6 = px.line(puntos, x='year', y='points', color='constructor', markers=True,
               color_discrete_map={'Ferrari': '#E10600', 'McLaren': '#C58800',
                                   'Mercedes': '#00BCBF', 'Red Bull': '#0600E1'},
               title='Puntos por temporada de las 4 grandes escuderías (2000-2024)')

# 7
df['decada'] = (df['year'] // 10) * 10
df['resultado'] = np.where(df['status'].str.contains('Finished|Lap'), 'Terminó', 'No terminó')
fig7 = px.histogram(df, x='decada', color='resultado', barnorm='percent',
                    color_discrete_sequence=complementario,
                    title='% de pilotos que terminan la carrera por década')

# 8
nacionalidades = ganadores['nationality'].value_counts().head(8).reset_index()
nacionalidades.columns = ['nacionalidad', 'victorias']
fig8 = px.pie(nacionalidades, names='nacionalidad', values='victorias', hole=0.4,
              color_discrete_sequence=triadico_gama,
              title='Victorias por nacionalidad del piloto (top 8)')

# 9
top3 = ['Lewis Hamilton', 'Michael Schumacher', 'Max Verstappen']
victorias_año = ganadores[ganadores['driver'].isin(top3)].groupby(['year', 'driver']).size().reset_index(name='victorias')
fig9 = px.bar(victorias_año, x='year', y='victorias', color='driver',
              color_discrete_sequence=analogo,
              title='Victorias por temporada de los 3 pilotos más ganadores')
fig9.add_annotation(x=2023, y=19, text='Verstappen: 19 victorias en 2023', showarrow=True)

# 10
top10_salida = df[(df['grid'] >= 1) & (df['grid'] <= 10)]
fig10 = px.box(top10_salida, x='grid', y='positionOrder',
               color_discrete_sequence=[monocromatico[5]],
               title='Posición final según la posición de salida')
fig10.update_yaxes(autorange='reversed')

# ---------------- Gráficas y descripciones ----------------
graficas = {
    'Carreras por temporada': (fig1, 'El número de carreras por año pasó de 7 en 1950 a 24 en 2024; la caída de 2020 fue por la pandemia. **Color:** un solo rojo F1, porque es una sola serie.'),
    'Top 10 pilotos': (fig2, 'Lewis Hamilton es el piloto con más victorias (más de 100), seguido de Michael Schumacher (91). **Color:** monocromático; el rojo más oscuro indica más victorias.'),
    'Top 10 escuderías': (fig3, 'Ferrari es la escudería más ganadora (casi 250 victorias), muy por encima de McLaren. **Color:** asignación estratégica; Ferrari en rojo y el resto en gris.'),
    'Mapa de circuitos': (fig4, 'La mayoría de los circuitos están en Europa, donde nació la F1. **Color:** monocromático; más oscuro y más grande = más carreras.'),
    'Posición de salida de los ganadores': (fig5, 'Casi 500 carreras las ganó quien salió en la pole. **Color:** un solo rojo F1; el rug muestra cada posición desde la que se ha ganado.'),
    'Puntos de las 4 grandes': (fig6, 'Cada escudería ha tenido su era: Ferrari, Red Bull, Mercedes y otra vez Red Bull. **Color:** gama tríada, con un color cercano al real de cada escudería.'),
    'Pilotos que terminan la carrera': (fig7, 'Antes de 2000 menos de la mitad terminaba la carrera; hoy más del 85% lo logra. **Color:** complementario, para contrastar 2 grupos opuestos.'),
    'Victorias por nacionalidad': (fig8, 'Los británicos tienen más de un tercio de las victorias, seguidos de los alemanes. **Color:** gama tríada, porque son categorías sin orden.'),
    'Los 3 pilotos más ganadores': (fig9, 'Schumacher dominó los 2000, Hamilton los 2010 y Verstappen los 2020. **Color:** análogo, para 3 categorías relacionadas.'),
    'Posición final vs salida': (fig10, 'Entre mejor es la posición de salida, mejor suele ser el resultado. **Color:** un rojo oscuro del monocromático, porque es una sola variable.'),
}

# ---------------- Dashboard ----------------
app = Dash(__name__)

app.layout = html.Div([
    html.H1('Dashboard de Fórmula 1 (1950 - 2024)'),
    dcc.Markdown('**Integrante:** Miguel Ángel Elizalde López - A01707720'),
    dcc.Dropdown(id='selector', options=list(graficas.keys()), value='Carreras por temporada'),
    html.H2(id='titulo'),
    dcc.Graph(id='grafica'),
    dcc.Markdown(id='descripcion'),
])


@app.callback(
    Output('titulo', 'children'),
    Output('grafica', 'figure'),
    Output('descripcion', 'children'),
    Input('selector', 'value'),
)
def actualizar(nombre):
    fig, texto = graficas[nombre]
    return nombre, fig, texto


if __name__ == '__main__':
    app.run(debug=True)
