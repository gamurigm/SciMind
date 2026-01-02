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
        """Generates selected visualizations and returns their paths."""
        results = {}
        viz_dir = self._ensure_dir(session_id)
        
        # Convert Pydantic model to dict if needed
        if hasattr(prisma, 'model_dump'):
            prisma = prisma.model_dump()
        elif not isinstance(prisma, dict):
            prisma = {}
        
        # Local import to avoid heavy startup cost
        import pandas as pd

        df = pd.DataFrame(papers)
        if df.empty:
            return {}

        # 1. Yearly Publication Trend
        results["yearly_trend"] = self.plot_yearly_trend(viz_dir, df)
        
        # 2. PRISMA Flow
        results["prisma_flow"] = self.plot_prisma_flow(viz_dir, prisma)
        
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





    def plot_prisma_flow(self, viz_dir: Path, prisma: Dict[str, Any]) -> str:
        """Generates a professional PRISMA Flowchart using Mermaid and pydantic-graph."""
        from app.services.prisma_graph_service import save_prisma_image

        # Convert Pydantic model to dict if needed
        if hasattr(prisma, 'model_dump'):
            prisma = prisma.model_dump()
        elif not isinstance(prisma, dict):
            prisma = {}

        # Extract counts for generate_prisma_mermaid
        id_count = prisma.get("identification", {}).get("count", 0)
        screen_count = prisma.get("screening", {}).get("count", 0)
        elig_count = prisma.get("eligibility", {}).get("count", 0)
        inc_count = prisma.get("included", {}).get("count", 0)
        
        # Calculate derived counts
        dup_count = max(0, id_count - screen_count)
        excl_screen = max(0, screen_count - elig_count)
        excl_elig = max(0, elig_count - inc_count)
        
        counts = {
            "identification": id_count,
            "duplicates_removed": dup_count,
            "screening": screen_count,
            "excluded_screening": excl_screen,
            "eligibility": elig_count,
            "excluded_eligibility": excl_elig,
            "included": inc_count
        }

        path = viz_dir / "prisma_flow.png"
        
        if save_prisma_image(counts, str(path)):
            return str(path)
        else:
            return ""




        plt.tight_layout()
        plt.savefig(path, dpi=300)
        plt.close()
        return str(path)

 
