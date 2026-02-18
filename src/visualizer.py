"""
Visualization Module
Create maps and plots for stress analysis
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, Normalize
import matplotlib.patches as mpatches
from pathlib import Path
import logging
from typing import Dict, Optional, Tuple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Visualizer:
    """
    Visualize spectral indices and stress classifications
    """
    
    # Color maps for different visualizations
    STRESS_COLORS = {
        0: (1.0, 0.0, 0.0),      # Red - Severe
        1: (1.0, 0.647, 0.0),    # Orange - Mild
        2: (0.0, 0.8, 0.0),      # Green - Healthy
        3: (0.5, 0.5, 0.5)       # Gray - No Data
    }
    
    def __init__(self, output_dir: str = "output"):
        """
        Initialize visualizer
        
        Args:
            output_dir: Directory to save visualizations
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Visualizer initialized. Output dir: {self.output_dir}")
    
    def plot_index(self,
                  index_array: np.ndarray,
                  title: str = "Index",
                  cmap: str = 'RdYlGn',
                  figsize: Tuple[int, int] = (10, 8),
                  save_path: Optional[str] = None) -> plt.Figure:
        """
        Plot a single spectral index
        
        Args:
            index_array: Index values
            title: Plot title
            cmap: Colormap name
            figsize: Figure size
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure object
        """
        fig, ax = plt.subplots(figsize=figsize)
        
        # Mask no-data values
        masked_array = np.ma.masked_invalid(index_array)
        
        im = ax.imshow(masked_array, cmap=cmap, interpolation='nearest')
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('Pixel X', fontsize=11)
        ax.set_ylabel('Pixel Y', fontsize=11)
        
        # Colorbar
        cbar = plt.colorbar(im, ax=ax, label='Index Value')
        
        # Statistics text
        stats_text = f"Min: {np.nanmin(index_array):.3f}\n"
        stats_text += f"Max: {np.nanmax(index_array):.3f}\n"
        stats_text += f"Mean: {np.nanmean(index_array):.3f}"
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes,
                fontsize=9, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=150, bbox_inches='tight')
            logger.info(f"Saved: {save_path}")
        
        return fig
    
    def plot_classification(self,
                           classified_array: np.ndarray,
                           title: str = "Stress Classification",
                           figsize: Tuple[int, int] = (10, 8),
                           save_path: Optional[str] = None) -> plt.Figure:
        """
        Plot stress classification with categorical colors
        
        Args:
            classified_array: Classification array (0=severe, 1=mild, 2=healthy, 3=no_data)
            title: Plot title
            figsize: Figure size
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure object
        """
        fig, ax = plt.subplots(figsize=figsize)
        
        # Create custom colormap
        colors = [self.STRESS_COLORS[i] for i in range(4)]
        cmap = ListedColormap(colors)
        
        # Plot
        im = ax.imshow(classified_array, cmap=cmap, interpolation='nearest', vmin=0, vmax=3)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('Pixel X', fontsize=11)
        ax.set_ylabel('Pixel Y', fontsize=11)
        
        # Legend
        patches = [
            mpatches.Patch(color=self.STRESS_COLORS[0], label='Severe Stress'),
            mpatches.Patch(color=self.STRESS_COLORS[1], label='Mild Stress'),
            mpatches.Patch(color=self.STRESS_COLORS[2], label='Healthy'),
            mpatches.Patch(color=self.STRESS_COLORS[3], label='No Data')
        ]
        ax.legend(handles=patches, loc='upper right', fontsize=10)
        
        # Count pixels
        unique, counts = np.unique(classified_array, return_counts=True)
        stats_text = "Pixel Distribution:\n"
        labels = ['Severe', 'Mild', 'Healthy', 'No Data']
        for val, count in zip(unique, counts):
            stats_text += f"{labels[val]}: {count}\n"
        
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes,
                fontsize=9, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=150, bbox_inches='tight')
            logger.info(f"Saved: {save_path}")
        
        return fig
    
    def plot_rgb_composite(self,
                          rgb_array: np.ndarray,
                          title: str = "RGB Composite",
                          figsize: Tuple[int, int] = (10, 8),
                          save_path: Optional[str] = None) -> plt.Figure:
        """
        Plot RGB composite image
        
        Args:
            rgb_array: RGB array (H x W x 3)
            title: Plot title
            figsize: Figure size
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure object
        """
        fig, ax = plt.subplots(figsize=figsize)
        
        # Ensure 0-255 range for display
        rgb_display = np.clip(rgb_array, 0, 255).astype(np.uint8)
        
        ax.imshow(rgb_display)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('Pixel X', fontsize=11)
        ax.set_ylabel('Pixel Y', fontsize=11)
        
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=150, bbox_inches='tight')
            logger.info(f"Saved: {save_path}")
        
        return fig
    
    def plot_comparison(self,
                       indices: Dict[str, np.ndarray],
                       figsize: Tuple[int, int] = (15, 5),
                       save_path: Optional[str] = None) -> plt.Figure:
        """
        Plot multiple indices side-by-side for comparison
        
        Args:
            indices: Dictionary of index arrays
            figsize: Figure size
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure object
        """
        n_indices = len(indices)
        fig, axes = plt.subplots(1, n_indices, figsize=figsize)
        
        if n_indices == 1:
            axes = [axes]
        
        for ax, (name, data) in zip(axes, indices.items()):
            masked_data = np.ma.masked_invalid(data)
            im = ax.imshow(masked_data, cmap='RdYlGn', interpolation='nearest')
            ax.set_title(f'{name}\n(μ={np.nanmean(data):.3f})', fontsize=11, fontweight='bold')
            ax.set_xlabel('Pixel X', fontsize=9)
            ax.set_ylabel('Pixel Y', fontsize=9)
            plt.colorbar(im, ax=ax)
        
        fig.suptitle('Spectral Indices Comparison', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=150, bbox_inches='tight')
            logger.info(f"Saved: {save_path}")
        
        return fig
    
    def plot_histogram(self,
                      index_array: np.ndarray,
                      title: str = "Index Distribution",
                      bins: int = 50,
                      figsize: Tuple[int, int] = (10, 6),
                      save_path: Optional[str] = None) -> plt.Figure:
        """
        Plot histogram of index values
        
        Args:
            index_array: Index values
            title: Plot title
            bins: Number of histogram bins
            figsize: Figure size
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure object
        """
        fig, ax = plt.subplots(figsize=figsize)
        
        valid_data = index_array[~np.isnan(index_array)].flatten()
        
        ax.hist(valid_data, bins=bins, color='steelblue', alpha=0.7, edgecolor='black')
        ax.axvline(np.mean(valid_data), color='red', linestyle='--', linewidth=2, label=f'Mean: {np.mean(valid_data):.3f}')
        ax.axvline(np.median(valid_data), color='green', linestyle='--', linewidth=2, label=f'Median: {np.median(valid_data):.3f}')
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('Index Value', fontsize=11)
        ax.set_ylabel('Frequency', fontsize=11)
        ax.legend(fontsize=10)
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=150, bbox_inches='tight')
            logger.info(f"Saved: {save_path}")
        
        return fig
    
    def create_dashboard(self,
                        rgb: np.ndarray,
                        indices: Dict[str, np.ndarray],
                        classifications: Dict[str, np.ndarray],
                        save_path: Optional[str] = None) -> plt.Figure:
        """
        Create comprehensive dashboard with multiple visualizations
        
        Args:
            rgb: RGB composite image
            indices: Dictionary of indices
            classifications: Dictionary of classifications
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure object
        """
        n_plots = 2 + len(indices)  # RGB + 1 classification + indices
        fig = plt.figure(figsize=(16, 12))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # RGB
        ax = fig.add_subplot(gs[0, 0])
        rgb_display = np.clip(rgb, 0, 255).astype(np.uint8)
        ax.imshow(rgb_display)
        ax.set_title('RGB Composite', fontweight='bold')
        ax.axis('off')
        
        # First classification
        first_class = list(classifications.items())[0]
        ax = fig.add_subplot(gs[0, 1])
        colors = [self.STRESS_COLORS[i] for i in range(4)]
        cmap = ListedColormap(colors)
        ax.imshow(first_class[1], cmap=cmap, vmin=0, vmax=3)
        ax.set_title(f'{first_class[0]} Classification', fontweight='bold')
        ax.axis('off')
        
        # Indices
        for idx, (name, data) in enumerate(indices.items()):
            row = (idx + 2) // 3
            col = (idx + 2) % 3
            if row < 3:  # Only plot up to 9 subplots
                ax = fig.add_subplot(gs[row, col])
                masked = np.ma.masked_invalid(data)
                im = ax.imshow(masked, cmap='RdYlGn')
                ax.set_title(f'{name}', fontweight='bold')
                ax.axis('off')
                plt.colorbar(im, ax=ax, fraction=0.046)
        
        fig.suptitle('Crop Stress Detection Dashboard', fontsize=16, fontweight='bold', y=0.995)
        
        if save_path:
            fig.savefig(save_path, dpi=150, bbox_inches='tight')
            logger.info(f"Saved: {save_path}")
        
        return fig
    
    def close_all(self):
        """Close all matplotlib figures"""
        plt.close('all')
        logger.info("Closed all figures")


# Example usage
if __name__ == "__main__":
    visualizer = Visualizer()
    
    # Test with synthetic data
    test_index = np.random.rand(256, 256) * 0.8
    test_classified = np.random.randint(0, 4, (256, 256))
    test_rgb = np.random.randint(0, 256, (256, 256, 3))
    
    visualizer.plot_index(test_index, title="Test Index", save_path="output/test_index.png")
    visualizer.plot_classification(test_classified, save_path="output/test_classification.png")
    visualizer.plot_rgb_composite(test_rgb, save_path="output/test_rgb.png")
