#!/usr/bin/env python3
"""
Heatmap Visualization Tool
Creates visual representations of risk heatmap data from the API
"""

import json
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from typing import Dict, List, Any, Optional
import requests
from datetime import datetime

class HeatmapVisualizer:
    """Visualizer for risk heatmap data"""
    
    def __init__(self):
        
        self.risk_colors = {
            'low': '#00ff00',      # Green
            'medium': '#ffff00',   # Yellow  
            'high': '#ff8800',     # Orange
            'very_high': '#ff0000' # Red
        }
        
        # Create custom colormap
        colors = ['#00ff00', '#ffff00', '#ff8800', '#ff0000']
        self.cmap = LinearSegmentedColormap.from_list('risk', colors, N=256)
    
    def load_heatmap_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Load heatmap data from API response or file"""
        if isinstance(data, str):
            # Load from file
            with open(data, 'r') as f:
                return json.load(f)
        return data
    
    def create_matplotlib_heatmap(self, heatmap_data: Dict[str, Any], 
                                output_file: str = None, 
                                show_plot: bool = True) -> None:
        """Create a matplotlib-based heatmap visualization"""
        
        features = heatmap_data.get('features', [])
        if not features:
            print("No features found in heatmap data")
            return
        
        # Extract data
        risk_scores = []
        centers_lat = []
        centers_lon = []
        risk_levels = []
        
        for feature in features:
            props = feature.get('properties', {})
            risk_scores.append(props.get('risk_score', 0))
            centers_lat.append(props.get('center_lat', 0))
            centers_lon.append(props.get('center_lon', 0))
            risk_levels.append(props.get('risk_level', 'low'))
        
        # Create figure
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Plot 1: Risk Score Heatmap
        scatter1 = ax1.scatter(centers_lon, centers_lat, 
                             c=risk_scores, 
                             cmap=self.cmap,
                             s=100, alpha=0.7,
                             edgecolors='black', linewidth=0.5)
        
        ax1.set_xlabel('Longitude')
        ax1.set_ylabel('Latitude')
        ax1.set_title('Risk Score Heatmap')
        ax1.grid(True, alpha=0.3)
        
        # Add colorbar
        cbar1 = plt.colorbar(scatter1, ax=ax1)
        cbar1.set_label('Risk Score')
        
        # Plot 2: Risk Level Categories
        risk_level_colors = [self.risk_colors.get(level, '#808080') for level in risk_levels]
        scatter2 = ax2.scatter(centers_lon, centers_lat, 
                             c=risk_level_colors,
                             s=100, alpha=0.7,
                             edgecolors='black', linewidth=0.5)
        
        ax2.set_xlabel('Longitude')
        ax2.set_ylabel('Latitude')
        ax2.set_title('Risk Level Categories')
        ax2.grid(True, alpha=0.3)
        
        # Add legend for risk levels
        legend_elements = [plt.scatter([], [], c=color, s=100, label=level.title())
                          for level, color in self.risk_colors.items()]
        ax2.legend(handles=legend_elements, loc='upper right')
        
        # Add metadata
        metadata = heatmap_data.get('metadata', {})
        bounds = metadata.get('bounds', {})
        grid_size = metadata.get('grid_size_km', 'N/A')
        total_cells = metadata.get('total_cells', len(features))
        
        fig.suptitle(f'Risk Heatmap - {total_cells} cells, {grid_size}km grid\n'
                    f'Bounds: {bounds.get("south", "N/A"):.2f}°-{bounds.get("north", "N/A"):.2f}°N, '
                    f'{bounds.get("west", "N/A"):.2f}°-{bounds.get("east", "N/A"):.2f}°E', 
                    fontsize=12)
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Heatmap saved to: {output_file}")
        
        if show_plot:
            plt.show()
    
    def create_risk_breakdown_chart(self, heatmap_data: Dict[str, Any], 
                                  output_file: str = None) -> None:
        """Create a breakdown chart of risk components"""
        
        features = heatmap_data.get('features', [])
        if not features:
            print("No features found in heatmap data")
            return
        
        # Extract risk components
        incident_risks = []
        weather_risks = []
        density_risks = []
        terrain_risks = []
        
        for feature in features:
            props = feature.get('properties', {})
            incident_risks.append(props.get('incident_risk', 0))
            weather_risks.append(props.get('weather_risk', 0))
            density_risks.append(props.get('density_risk', 0))
            terrain_risks.append(props.get('terrain_risk', 0))
        
        # Create subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
        
        # Plot each risk component
        components = [
            (incident_risks, 'Incident Risk', ax1, 'Reds'),
            (weather_risks, 'Weather Risk', ax2, 'Blues'),
            (density_risks, 'Density Risk', ax3, 'Greens'),
            (terrain_risks, 'Terrain Risk', ax4, 'Oranges')
        ]
        
        for risks, title, ax, cmap in components:
            if any(r > 0 for r in risks):  # Only plot if there are non-zero values
                ax.hist(risks, bins=20, alpha=0.7, color=plt.cm.get_cmap(cmap)(0.6))
                ax.set_title(title)
                ax.set_xlabel('Risk Score')
                ax.set_ylabel('Frequency')
                ax.grid(True, alpha=0.3)
            else:
                ax.text(0.5, 0.5, 'No Data', ha='center', va='center', 
                       transform=ax.transAxes, fontsize=14)
                ax.set_title(title)
        
        plt.suptitle('Risk Component Distribution', fontsize=16)
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Risk breakdown saved to: {output_file}")
        
        plt.show()
    
    def generate_summary_report(self, heatmap_data: Dict[str, Any]) -> str:
        """Generate a text summary of the heatmap data"""
        
        features = heatmap_data.get('features', [])
        metadata = heatmap_data.get('metadata', {})
        
        if not features:
            return "No features found in heatmap data"
        
        # Calculate statistics
        risk_scores = [f.get('properties', {}).get('risk_score', 0) for f in features]
        risk_levels = [f.get('properties', {}).get('risk_level', 'low') for f in features]
        
        # Count risk levels
        level_counts = {}
        for level in risk_levels:
            level_counts[level] = level_counts.get(level, 0) + 1
        
        # Calculate averages
        avg_risk = np.mean(risk_scores)
        max_risk = np.max(risk_scores)
        min_risk = np.min(risk_scores)
        
        # Generate report
        report = f"""
=== RISK HEATMAP SUMMARY ===
Generated: {heatmap_data.get('timestamp', 'Unknown')}

REGION INFORMATION:
- Total Cells: {metadata.get('total_cells', len(features))}
- Grid Size: {metadata.get('grid_size_km', 'N/A')} km
- Time Range: {metadata.get('time_range_hours', 'N/A')} hours
- Bounds: {metadata.get('bounds', {})}

RISK STATISTICS:
- Average Risk Score: {avg_risk:.2f}
- Maximum Risk Score: {max_risk:.2f}
- Minimum Risk Score: {min_risk:.2f}

RISK LEVEL DISTRIBUTION:
"""
        
        for level, count in level_counts.items():
            percentage = (count / len(features)) * 100
            report += f"- {level.title()}: {count} cells ({percentage:.1f}%)\n"
        
        # Risk components
        risk_components = metadata.get('risk_components', {})
        report += f"\nRISK COMPONENTS INCLUDED:\n"
        for component, included in risk_components.items():
            status = "✓" if included else "✗"
            report += f"- {component.title()}: {status}\n"
        
        return report

def fetch_heatmap_from_api(base_url: str = "http://localhost:8000", 
                          request_data: Dict[str, Any] = None) -> Dict[str, Any]:
    """Fetch heatmap data from the API"""
    
    if request_data is None:
        request_data = {
            "region_bounds": {
                "min_lat": 26.0,
                "max_lat": 26.3,
                "min_lon": 91.6,
                "max_lon": 92.0
            },
            "grid_size_km": 2,
            "time_range_hours": 24,
            "include_weather": True,
            "include_incidents": True,
            "include_tourist_density": True
        }
    
    try:
        response = requests.post(f"{base_url}/api/heatmap/risk-heatmap", json=request_data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from API: {e}")
        return {}

def main():
    """Main function to demonstrate the visualizer"""
    
    print("=== Heatmap Visualizer ===\n")
    
    # Initialize visualizer
    visualizer = HeatmapVisualizer()
    
    # Option 1: Fetch from API
    print("1. Fetching heatmap data from API...")
    heatmap_data = fetch_heatmap_from_api()
    
    if not heatmap_data:
        print("Failed to fetch data from API. Using sample data...")
        # Option 2: Use sample data
        heatmap_data = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {
                        "risk_score": 2.7,
                        "risk_level": "low",
                        "center_lat": 26.1,
                        "center_lon": 91.8,
                        "incident_risk": 1.2,
                        "weather_risk": 0.8,
                        "density_risk": 0.5,
                        "terrain_risk": 0.2
                    }
                }
            ],
            "metadata": {
                "total_cells": 1,
                "grid_size_km": 2,
                "bounds": {"north": 26.3, "south": 26.0, "east": 92.0, "west": 91.6}
            },
            "timestamp": datetime.now().isoformat()
        }
    
  
    print("\n2. Generating summary report...")
    report = visualizer.generate_summary_report(heatmap_data)
    print(report)
    
    
    print("\n3. Creating heatmap visualization...")
    visualizer.create_matplotlib_heatmap(heatmap_data, 
                                       output_file="heatmap_visualization.png")
    
    print("\n4. Creating risk breakdown chart...")
    visualizer.create_risk_breakdown_chart(heatmap_data, 
                                         output_file="risk_breakdown.png")
    
    print("\n=== Visualization Complete ===")

if __name__ == "__main__":
    main()





