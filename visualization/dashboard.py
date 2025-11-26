import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.graph_objs as go
import pandas as pd
from datetime import datetime

# Coordinator sınıfının tipini belirtmek için
from typing import Any

def create_dashboard_app(coordinator: Any):
    """
    Dash uygulamasını oluşturur ve yapılandırır.
    Args:
        coordinator: Başlatılmış Coordinator nesnesi.
    """
    app = dash.Dash(__name__, title="SentimentSwarm Dashboard")

    # Basit bir CSS düzeni
    app.layout = html.Div([
        # Başlık
        html.H1("SentimentSwarm: Multi-Agent Market Analysis", 
                style={'textAlign': 'center', 'color': '#2c3e50', 'fontFamily': 'Arial'}),
        
        html.Div(f"Mod: {'DEMO' if coordinator.config['system']['demo_mode'] else 'LIVE'}", 
                 style={'textAlign': 'center', 'marginBottom': '20px', 'fontWeight': 'bold'}),

        # Güncelleme Butonu ve Otomatik Yenileme
        html.Div([
            html.Button('Analizi Yenile', id='refresh-button', n_clicks=0, 
                        style={'fontSize': '16px', 'padding': '10px 20px', 'backgroundColor': '#3498db', 'color': 'white', 'border': 'none', 'borderRadius': '5px'}),
            dcc.Interval(
                id='interval-component',
                interval=60*1000, # her 60 saniyede bir otomatik yenile
                n_intervals=0
            )
        ], style={'textAlign': 'center', 'marginBottom': '30px'}),

        # Ana İçerik Alanı (Grafikler buraya gelecek)
        html.Div(id='live-content', style={'padding': '20px'})
    ])

    @app.callback(
        Output('live-content', 'children'),
        [Input('refresh-button', 'n_clicks'),
         Input('interval-component', 'n_intervals')]
    )
    def update_dashboard(n_clicks, n_intervals):
        # 1. Analizi Çalıştır
        print(f"Dashboard güncellemesi tetiklendi... (Click: {n_clicks})")
        results = coordinator.run_analysis()
        
        # 2. Sonuçları Görselleştir
        graphs = []
        
        for ticker, data in results.items():
            # Her bir hisse için bir kart oluştur
            card = create_ticker_card(ticker, data)
            graphs.append(card)
            
        return html.Div(graphs)

    return app

def create_ticker_card(ticker, data):
    """Tek bir hisse senedi için detaylı görsel kart oluşturur."""
    consensus = data['consensus']
    details = data['agent_details']
    uncertainty = data['uncertainty']
    
    # Renk belirleme (Yeşil: AL, Kırmızı: SAT, Gri: TUT)
    action = consensus['action']
    if action == "BUY":
        color = "#2ecc71" # Yeşil
    elif action == "SELL":
        color = "#e74c3c" # Kırmızı
    else:
        color = "#95a5a6" # Gri

    # Ajanların Sentiment Bar Grafiği
    agents = ['News', 'Technical', 'Social', 'Macro']
    sentiments = [
        details['news']['sentiment'],
        details['technical']['sentiment'],
        details['social']['sentiment'],
        details['macro']['sentiment']
    ]
    
    bar_chart = dcc.Graph(
        figure={
            'data': [go.Bar(
                x=agents,
                y=sentiments,
                marker_color=['#3498db', '#f1c40f', '#9b59b6', '#34495e']
            )],
            'layout': go.Layout(
                title=f'{ticker} - Ajan Görüşleri',
                yaxis={'range': [-1, 1], 'title': 'Sentiment'},
                margin={'l': 40, 'b': 40, 't': 40, 'r': 40},
                height=300
            )
        }
    )

    # Kart Düzeni
    card_style = {
        'border': f'2px solid {color}',
        'borderRadius': '10px',
        'padding': '20px',
        'marginBottom': '30px',
        'boxShadow': '0 4px 8px 0 rgba(0,0,0,0.2)',
        'backgroundColor': '#fff'
    }

    return html.Div([
        html.Div([
            html.H2(f"{ticker}: {action}", style={'color': color, 'display': 'inline-block', 'marginRight': '20px'}),
            html.Span(f"Confidence: {consensus['confidence']:.2f} | Uncertainty: {uncertainty:.2f}", 
                      style={'fontSize': '14px', 'color': '#7f8c8d'})
        ], style={'borderBottom': '1px solid #eee', 'paddingBottom': '10px'}),
        
        html.Div([
            html.Div(bar_chart, style={'width': '60%', 'display': 'inline-block'}),
            html.Div([
                html.H4("Detaylar"),
                html.Ul([
                    html.Li(f"Market Sentiment: {consensus['market_sentiment']:.2f}"),
                    html.Li(f"Technical Trend: {details['technical'].get('details', {}).get('Trend', 'N/A')}"),
                    html.Li(f"News Volume: {details['news'].get('details', {}).get('news_count', 0)}"),
                    html.Li(f"Uncertainty Level: {'YÜKSEK' if uncertainty > 0.5 else 'DÜŞÜK'}")
                ])
            ], style={'width': '35%', 'display': 'inline-block', 'verticalAlign': 'top', 'paddingLeft': '5%'})
        ])
    ], style=card_style)