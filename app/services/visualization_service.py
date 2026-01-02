import os
from typing import List, Dict, Any, Optional, TYPE_CHECKING
from pathlib import Path

# Use Agg backend for non-interactive environments — must set BEFORE pyplot import
import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import matplotlib.patches as patches

if TYPE_CHECKING:
    import pandas as pd

class VisualizationService:
    """Service to generate attractive statistical visualizations for SLR reports."""
    
    def __init__(self, output_dir: str = "outputs"):
        self.output_dir = Path(output_dir)
        # Lazy import seaborn to avoid heavy top-level imports during multiprocessing spawn
        import seaborn as sns
        sns.set_theme(style="whitegrid", palette="muted")
        # Custom color palette for premium look
        self.colors = ["#2ecc71", "#3498db", "#9b59b6", "#e74c3c", "#f39c12", "#1abc9c"]

    def _ensure_dir(self, session_id: str) -> Path:
        path = self.output_dir / session_id / "visualizations"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def generate_all_visualizations(self, session_id: str, papers: List[Dict[str, Any]], prisma: Dict[str, Any]) -> Dict[str, str]:
        """Generates all 6 selected visualizations and returns their paths."""
        results = {}
        viz_dir = self._ensure_dir(session_id)
        
        # Local import to avoid heavy startup cost
        import pandas as pd

        df = pd.DataFrame(papers)
        if df.empty:
            return {}

        # 1. Yearly Publication Trend
        results["yearly_trend"] = self.plot_yearly_trend(viz_dir, df)
        
        # 2. Publisher Distribution
        results["publisher_dist"] = self.plot_publisher_dist(viz_dir, df)
        
        # 3. Keyword Analysis (Word Cloud & Freq)
        results["keyword_analysis"] = self.plot_keyword_analysis(viz_dir, df)
        
        # 4. PRISMA Flow
        results["prisma_flow"] = self.plot_prisma_flow(viz_dir, prisma)
        
        # 5. Quality Distribution
        results["quality_dist"] = self.plot_quality_scores(viz_dir, df)
        
        # 6. Knowledge Network
        results["network_graph"] = self.plot_knowledge_network(viz_dir, df)
        
        return results

    def plot_yearly_trend(self, viz_dir: Path, df: Any, year_range: Optional[tuple] = None) -> str:
        if 'year' not in df or df['year'].isnull().all():
            return ""
        
        import pandas as pd
        df = df.copy()
        df['year'] = pd.to_numeric(df['year'], errors='coerce')
        
        if year_range:
            min_allowed_year, max_allowed_year = year_range
        else:
            # Default fallback
            import datetime
            max_allowed_year = datetime.datetime.now().year
            min_allowed_year = max_allowed_year - 4
            
        df = df[(df['year'] >= min_allowed_year) & (df['year'] <= max_allowed_year)]
        
        if df.empty and not year_range:
            return ""

        plt.figure(figsize=(10, 6))
        # Ensure we show all years in the range even if count is 0
        all_years = range(int(min_allowed_year), int(max_allowed_year) + 1)
        counts = df['year'].value_counts().reindex(all_years, fill_value=0).sort_index()
        
        import seaborn as sns

        sns.lineplot(x=counts.index, y=counts.values, marker='o', markersize=8, linewidth=3, color='#3498db', label='Artículos por año')
        plt.fill_between(counts.index, counts.values, alpha=0.15, color='#3498db')
        
        # Add a subtle trend line or markers
        for x, y in zip(counts.index, counts.values):
            plt.text(x, y + 0.2, str(int(y)), ha='center', va='bottom', fontweight='bold', color='#2c3e50')

        plt.title('Tendencia de Publicación Anual', fontsize=16, pad=20, fontweight='bold')
        plt.xlabel('Año', fontsize=12)
        plt.ylabel('Cantidad de Artículos', fontsize=12)
        plt.xticks(all_years)
        plt.ylim(0, max(counts.values) + 1.5 if not counts.empty else 5)
        plt.grid(True, linestyle='--', alpha=0.6)
        
        path = viz_dir / "yearly_trend.png"
        plt.tight_layout()
        plt.savefig(path, dpi=300)
        plt.close()
        return str(path)

    def plot_publisher_dist(self, viz_dir: Path, df: Any) -> str:
        if 'source' not in df:
            return ""
        import seaborn as sns

        plt.figure(figsize=(10, 6))
        source_counts = df['source'].value_counts()

        sns.barplot(x=source_counts.index, y=source_counts.values, palette="viridis")
        
        plt.title('Distribución por Fuente / Base de Datos', fontsize=15, pad=20)
        plt.xlabel('Fuente', fontsize=12)
        plt.ylabel('Cantidad', fontsize=12)
        
        path = viz_dir / "publisher_dist.png"
        plt.tight_layout()
        plt.savefig(path, dpi=300)
        plt.close()
        return str(path)

    def plot_keyword_analysis(self, viz_dir: Path, df: Any) -> Dict[str, str]:
        # Extract keywords from abstract or keywords field if available
        import numpy as np
        from wordcloud import WordCloud

        text = " ".join(df['abstract'].dropna())
        if not text:
            return {}

        # 1. Word Cloud
        wc = WordCloud(width=800, height=400, background_color='white', colormap='plasma', max_words=50).generate(text)
        
        # Convert to array manually to avoid compatibility issues with some numpy/wordcloud versions
        img = np.array(wc.to_image())
        
        plt.figure(figsize=(12, 6))
        plt.imshow(img, interpolation='bilinear')
        plt.axis('off')
        plt.title('Análisis de Términos (Word Cloud)', fontsize=15, pad=20)
        
        wc_path = viz_dir / "wordcloud.png"
        plt.savefig(wc_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. Top 10 Freq (Simple implementation)
        from collections import Counter
        import re
        words = re.findall(r'\w+', text.lower())
        stopwords_en = {'the', 'a', 'an', 'and', 'in', 'on', 'at', 'for', 'with', 'by', 'of', 'to', 'is', 'it', 'that', 'as', 'this', 'was', 'from', 'we', 'are', 'paper', 'research', 'study', 'using', 'based', 'results'}
        stopwords_es = {'el', 'la', 'los', 'las', 'un', 'una', 'unos', 'unas', 'y', 'e', 'o', 'u', 'en', 'de', 'del', 'al', 'con', 'por', 'para', 'como', 'su', 'sus', 'que', 'se', 'lo', 'esto', 'esta', 'este', 'uso', 'base', 'estudio', 'investigacion'}
        stopwords = stopwords_en.union(stopwords_es)
        filtered_words = [w for w in words if len(w) > 3 and w not in stopwords]
        common = Counter(filtered_words).most_common(10)
        
        if common:
            plt.figure(figsize=(10, 6))
            labels, values = zip(*common)
            import seaborn as sns
            sns.barplot(x=list(values), y=list(labels), palette="magma")
            plt.title('Top 10 Términos Frecuentes', fontsize=15)
            freq_path = viz_dir / "keyword_freq.png"
            plt.tight_layout()
            plt.savefig(freq_path, dpi=300)
            plt.close()
            return {"wordcloud": str(wc_path), "freq_bar": str(freq_path)}
        
        return {"wordcloud": str(wc_path)}

    def plot_prisma_flow(self, viz_dir: Path, prisma: Dict[str, Any]) -> str:
        """Generates a professional PRISMA Flowchart using Matplotlib."""
        plt.figure(figsize=(8, 10))
        ax = plt.gca()
        ax.axis('off')

        # Define stages and arrows
        stages = [
            ("Identificación", prisma.get("identification", {}).get("count", 0)),
            ("Cribado (Screening)", prisma.get("screening", {}).get("count", 0)),
            ("Elegibilidad", prisma.get("eligibility", {}).get("count", 0)),
            ("Incluidos", prisma.get("included", {}).get("count", 0))
        ]
        
        y_pos = 0.9
        box_width = 0.6
        box_height = 0.1
        
        for i, (name, count) in enumerate(stages):
            # Draw box
            rect = patches.Rectangle((0.2, y_pos - box_height), box_width, box_height, 
                                     linewidth=2, edgecolor='#2c3e50', facecolor='#ecf0f1', alpha=0.9)
            ax.add_patch(rect)
            
            # Text inside box
            plt.text(0.5, y_pos - box_height/2, f"{name}\n(n = {count})", 
                     ha='center', va='center', fontsize=11, fontweight='bold')
            
            # Draw arrow to next stage
            if i < len(stages) - 1:
                plt.arrow(0.5, y_pos - box_height, 0, -0.1, head_width=0.03, head_length=0.03, fc='#2c3e50', ec='#2c3e50')
                y_pos -= 0.2
        
        plt.title('Diagrama de Flujo PRISMA', fontsize=16, pad=30, fontweight='bold')
        
        path = viz_dir / "prisma_flow.png"
        plt.savefig(path, dpi=300, bbox_inches='tight')
        plt.close()
        return str(path)

    def plot_quality_scores(self, viz_dir: Path, df: Any) -> str:
        # Check if quality data exists in 'quality' column (from dict)
        scores = []
        for q in df.get('quality', []):
            if q and isinstance(q, dict):
                scores.append(q.get('normalized_score', 0))
        
        if not scores:
            # Fallback to relevance_score if quality assessment wasn't run
            scores = df.get('relevance_score', []).tolist()
            if not any(scores): return ""

        import seaborn as sns

        plt.figure(figsize=(10, 6))
        sns.histplot(scores, kde=True, color="#9b59b6", bins=10)
        
        plt.title('Distribución de Puntuaciones de Calidad / Relevancia', fontsize=15, pad=20)
        plt.xlabel('Puntuación Normalizada (0-1)', fontsize=12)
        plt.ylabel('Frecuencia', fontsize=12)
        
        path = viz_dir / "quality_dist.png"
        plt.tight_layout()
        plt.savefig(path, dpi=300)
        plt.close()
        return str(path)

    def plot_knowledge_network(self, viz_dir: Path, df: Any) -> str:
        """Generates a Knowledge Network Graph showing connections between topics/papers."""
        import networkx as nx
        import re

        G = nx.Graph()

        # Simplified: Connect papers that share common high-frequency words in title
        # In a real scenario, this would use Graphiti nodes/edges
        titles = df['title'].tolist()
        for i, title1 in enumerate(titles):
            G.add_node(i, label=title1[:20] + "...")
            for j in range(i + 1, len(titles)):
                title2 = titles[j]
                # Simple intersection of words as weight
                words1 = set(re.findall(r'\w+', title1.lower()))
                words2 = set(re.findall(r'\w+', title2.lower()))
                common = words1.intersection(words2) - {'and', 'the', 'with', 'for', 'using', 'based'}
                if len(common) >= 2:
                    G.add_edge(i, j, weight=len(common))

        if G.number_of_nodes() == 0:
            return ""

        plt.figure(figsize=(12, 12))
        pos = nx.spring_layout(G, k=0.5, iterations=50)
        
        # Draw nodes
        nx.draw_networkx_nodes(G, pos, node_size=700, node_color="#3498db", alpha=0.8)
        
        # Draw edges
        edges = G.edges()
        weights = [G[u][v]['weight'] for u, v in edges]
        nx.draw_networkx_edges(G, pos, width=weights, edge_color="#95a5a6", alpha=0.5)
        
        # Draw labels
        labels = nx.get_node_attributes(G, 'label')
        nx.draw_networkx_labels(G, pos, labels, font_size=8, font_family='sans-serif')
        
        plt.title('Grafo de Red de Conocimiento (Temas Conectados)', fontsize=18, pad=20)
        plt.axis('off')
        
        path = viz_dir / "knowledge_network.png"
        plt.tight_layout()
        plt.savefig(path, dpi=300)
        plt.close()
        return str(path)

 
