"""
Christmas Gift Exchange Graph Simulation

Simulates a family gift exchange where each person draws a name from a hat
(excluding themselves), creating a directed graph. Analyzes the distribution
of connected components (cycles) in the resulting derangements.

Author: Generated with Claude Code
"""

import random
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import networkx as nx
from collections import Counter, defaultdict
from typing import List, Tuple, Dict
import argparse


def generate_derangement(n: int) -> List[int]:
    """
    Generate a random derangement (permutation with no fixed points).

    Uses rejection sampling: generate random permutations until we get one
    where no element maps to itself.

    Args:
        n: Number of people in the gift exchange

    Returns:
        List where index i contains the person that person i gives a gift to
    """
    if n < 2:
        raise ValueError("Need at least 2 people for a gift exchange")

    while True:
        perm = list(range(n))
        random.shuffle(perm)
        # Check if it's a derangement (no fixed points)
        if all(perm[i] != i for i in range(n)):
            return perm


def find_cycles(permutation: List[int]) -> List[List[int]]:
    """
    Find all cycles in a permutation.

    Args:
        permutation: A permutation represented as a list

    Returns:
        List of cycles, where each cycle is a list of elements
    """
    n = len(permutation)
    visited = [False] * n
    cycles = []

    for start in range(n):
        if visited[start]:
            continue

        cycle = []
        current = start
        while not visited[current]:
            visited[current] = True
            cycle.append(current)
            current = permutation[current]

        cycles.append(cycle)

    return cycles


def analyze_derangement(permutation: List[int]) -> Tuple[int, List[int]]:
    """
    Analyze a derangement to find number of components and their sizes.

    Args:
        permutation: A derangement

    Returns:
        Tuple of (number of cycles, list of cycle sizes)
    """
    cycles = find_cycles(permutation)
    num_cycles = len(cycles)
    cycle_sizes = sorted([len(c) for c in cycles], reverse=True)
    return num_cycles, cycle_sizes


def run_simulation(n: int, num_trials: int = 10000) -> Dict:
    """
    Run Monte Carlo simulation for a given N.

    Args:
        n: Number of people
        num_trials: Number of simulations to run

    Returns:
        Dictionary with simulation results
    """
    num_components_list = []
    all_cycle_sizes = []

    for _ in range(num_trials):
        derangement = generate_derangement(n)
        num_cycles, cycle_sizes = analyze_derangement(derangement)
        num_components_list.append(num_cycles)
        all_cycle_sizes.extend(cycle_sizes)

    return {
        'n': n,
        'num_components': num_components_list,
        'cycle_sizes': all_cycle_sizes,
        'mean_components': np.mean(num_components_list),
        'std_components': np.std(num_components_list),
        'component_distribution': Counter(num_components_list),
        'size_distribution': Counter(all_cycle_sizes)
    }


def run_full_simulation(max_n: int, num_trials: int = 10000) -> List[Dict]:
    """
    Run simulation for all N from 2 to max_n.

    Args:
        max_n: Maximum number of people to simulate
        num_trials: Number of trials per N value

    Returns:
        List of result dictionaries for each N
    """
    results = []
    for n in range(2, max_n + 1):
        print(f"Simulating N = {n}...")
        result = run_simulation(n, num_trials)
        results.append(result)
        print(f"  Mean components: {result['mean_components']:.3f} ± {result['std_components']:.3f}")
    return results


def subfactorial(n: int) -> int:
    """
    Compute the subfactorial (number of derangements) of n.

    D_n = n! * sum_{k=0}^{n} (-1)^k / k!

    Uses the recurrence: D_n = (n-1) * (D_{n-1} + D_{n-2})
    """
    if n == 0:
        return 1
    if n == 1:
        return 0

    d_prev2, d_prev1 = 1, 0  # D_0, D_1
    for i in range(2, n + 1):
        d_curr = (i - 1) * (d_prev1 + d_prev2)
        d_prev2, d_prev1 = d_prev1, d_curr
    return d_prev1


def expected_cycles_derangement(n: int) -> float:
    """
    Compute the exact expected number of cycles in a random derangement of n elements.

    E[cycles in D_n] = sum_{k=2}^{n} C(n,k) * (k-1)! * D_{n-k} / D_n

    where D_m is the subfactorial (number of derangements of m elements).
    """
    if n < 2:
        return 0

    from math import comb, factorial

    D_n = subfactorial(n)
    if D_n == 0:
        return 0

    expected = 0.0
    for k in range(2, n + 1):
        # Number of ways to have a specific k-cycle in a derangement:
        # C(n,k) * (k-1)! * D_{n-k}
        D_nk = subfactorial(n - k)
        contribution = comb(n, k) * factorial(k - 1) * D_nk / D_n
        expected += contribution

    return expected


def plot_mean_components(results: List[Dict]) -> go.Figure:
    """Create plot of mean number of components vs N."""
    ns = [r['n'] for r in results]
    means = [r['mean_components'] for r in results]
    stds = [r['std_components'] for r in results]

    # Theoretical expected values
    harmonic = [sum(1/k for k in range(1, n+1)) for n in ns]
    derangement_expected = [expected_cycles_derangement(n) for n in ns]

    fig = go.Figure()

    # Simulated data with error bars
    fig.add_trace(go.Scatter(
        x=ns, y=means,
        mode='markers+lines',
        name='Simulated Mean',
        marker=dict(size=10, color='#e74c3c'),
        line=dict(width=2, color='#e74c3c'),
        error_y=dict(type='data', array=stds, visible=True, color='#e74c3c')
    ))

    # Exact theoretical curve for derangements
    fig.add_trace(go.Scatter(
        x=ns, y=derangement_expected,
        mode='lines',
        name='Exact E[cycles] for Derangements',
        line=dict(width=3, color='#2ecc71')
    ))

    # Harmonic numbers (for reference)
    fig.add_trace(go.Scatter(
        x=ns, y=harmonic,
        mode='lines',
        name='Harmonic Number H_n (permutations)',
        line=dict(width=2, dash='dash', color='#3498db')
    ))

    fig.update_layout(
        title=dict(
            text='Mean Number of Gift Exchange Cycles vs Family Size',
            font=dict(size=20)
        ),
        xaxis_title='Number of People (N)',
        yaxis_title='Mean Number of Cycles',
        template='plotly_white',
        legend=dict(x=0.02, y=0.98),
        font=dict(size=14),
        width=900,
        height=600
    )

    return fig


def plot_component_distribution(results: List[Dict], selected_ns: List[int] = None) -> go.Figure:
    """Create histogram of component count distribution for selected N values."""
    if selected_ns is None:
        # Select a few interesting N values
        all_ns = [r['n'] for r in results]
        selected_ns = [n for n in [5, 10, 20, 50] if n in all_ns]
        if not selected_ns:
            selected_ns = all_ns[:4]

    colors = px.colors.qualitative.Set2

    fig = go.Figure()

    for i, n in enumerate(selected_ns):
        result = next((r for r in results if r['n'] == n), None)
        if result is None:
            continue

        dist = result['component_distribution']
        x = sorted(dist.keys())
        y = [dist[k] / sum(dist.values()) for k in x]

        fig.add_trace(go.Bar(
            x=x, y=y,
            name=f'N = {n}',
            marker_color=colors[i % len(colors)],
            opacity=0.7
        ))

    fig.update_layout(
        title=dict(
            text='Distribution of Number of Cycles',
            font=dict(size=20)
        ),
        xaxis_title='Number of Cycles',
        yaxis_title='Probability',
        barmode='group',
        template='plotly_white',
        legend=dict(x=0.98, y=0.98, xanchor='right'),
        font=dict(size=14),
        width=900,
        height=600
    )

    return fig


def plot_cycle_size_distribution(results: List[Dict], selected_ns: List[int] = None) -> go.Figure:
    """Create histogram of cycle size distribution for selected N values."""
    if selected_ns is None:
        all_ns = [r['n'] for r in results]
        selected_ns = [n for n in [10, 20, 50] if n in all_ns]
        if not selected_ns:
            selected_ns = all_ns[-3:] if len(all_ns) >= 3 else all_ns

    colors = px.colors.qualitative.Set1

    fig = go.Figure()

    # Find the maximum cycle size across all selected Ns
    max_cycle_size = max(selected_ns)

    for i, n in enumerate(selected_ns):
        result = next((r for r in results if r['n'] == n), None)
        if result is None:
            continue

        dist = result['size_distribution']
        total = sum(dist.values())

        # Create full range of x values (2 to n) to show gaps for impossible sizes
        x = list(range(2, n + 1))
        y = [dist.get(k, 0) / total for k in x]

        fig.add_trace(go.Bar(
            x=x, y=y,
            name=f'N = {n}',
            marker_color=colors[i % len(colors)],
            opacity=0.7
        ))

    fig.update_layout(
        title=dict(
            text='Distribution of Cycle Sizes<br><sub>Note: (N-1)-cycles are impossible in derangements</sub>',
            font=dict(size=20)
        ),
        xaxis_title='Cycle Size',
        yaxis_title='Probability',
        barmode='group',
        template='plotly_white',
        legend=dict(x=0.98, y=0.98, xanchor='right'),
        font=dict(size=14),
        width=900,
        height=600
    )

    return fig


def plot_heatmap_components(results: List[Dict]) -> go.Figure:
    """Create heatmap showing probability of k cycles for each N."""
    max_n = max(r['n'] for r in results)
    max_cycles = max(max(r['component_distribution'].keys()) for r in results)

    # Create matrix
    matrix = np.zeros((max_n - 1, max_cycles))

    for r in results:
        n = r['n']
        dist = r['component_distribution']
        total = sum(dist.values())
        for k, count in dist.items():
            matrix[n - 2, k - 1] = count / total

    fig = go.Figure(data=go.Heatmap(
        z=matrix,
        x=list(range(1, max_cycles + 1)),
        y=list(range(2, max_n + 1)),
        colorscale='Viridis',
        colorbar=dict(title='Probability')
    ))

    fig.update_layout(
        title=dict(
            text='Probability of k Cycles Given N People',
            font=dict(size=20)
        ),
        xaxis_title='Number of Cycles (k)',
        yaxis_title='Number of People (N)',
        template='plotly_white',
        font=dict(size=14),
        width=900,
        height=700
    )

    return fig


def create_gift_graph(permutation: List[int], names: List[str] = None) -> nx.DiGraph:
    """
    Create a NetworkX directed graph from a permutation.

    Args:
        permutation: The gift exchange permutation
        names: Optional list of names for the nodes

    Returns:
        NetworkX DiGraph
    """
    n = len(permutation)
    if names is None:
        names = [f"Person {i+1}" for i in range(n)]

    G = nx.DiGraph()
    G.add_nodes_from(range(n))

    for i, target in enumerate(permutation):
        G.add_edge(i, target)

    # Add names as node attributes
    for i, name in enumerate(names):
        G.nodes[i]['name'] = name

    return G


def plot_network_graph(permutation: List[int], title: str = "Gift Exchange Network",
                       names: List[str] = None) -> go.Figure:
    """
    Create a beautiful network visualization of the gift exchange.

    Args:
        permutation: The gift exchange permutation
        title: Title for the plot
        names: Optional list of names

    Returns:
        Plotly figure
    """
    n = len(permutation)
    if names is None:
        names = [f"P{i+1}" for i in range(n)]

    G = create_gift_graph(permutation, names)
    cycles = find_cycles(permutation)

    # Assign colors to cycles
    cycle_colors = px.colors.qualitative.Set1 + px.colors.qualitative.Set2
    node_colors = [''] * n
    for i, cycle in enumerate(cycles):
        color = cycle_colors[i % len(cycle_colors)]
        for node in cycle:
            node_colors[node] = color

    # Use circular layout for each cycle, arranged in a larger circle
    pos = {}
    num_cycles = len(cycles)

    if num_cycles == 1:
        # Single cycle - use circular layout
        pos = nx.circular_layout(G)
    else:
        # Multiple cycles - arrange cycles in a larger pattern
        for cycle_idx, cycle in enumerate(cycles):
            cycle_size = len(cycle)
            # Position of this cycle's center
            angle = 2 * np.pi * cycle_idx / num_cycles
            center_x = 2 * np.cos(angle)
            center_y = 2 * np.sin(angle)

            # Arrange nodes in this cycle in a small circle
            radius = 0.3 + 0.1 * cycle_size
            for i, node in enumerate(cycle):
                node_angle = 2 * np.pi * i / cycle_size
                pos[node] = (
                    center_x + radius * np.cos(node_angle),
                    center_y + radius * np.sin(node_angle)
                )

    # Create edge traces
    edge_x = []
    edge_y = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=2, color='#888'),
        hoverinfo='none',
        mode='lines'
    )

    # Create arrow annotations for direction
    annotations = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        # Arrow at 80% of the way to show direction
        ax = x0 + 0.7 * (x1 - x0)
        ay = y0 + 0.7 * (y1 - y0)
        annotations.append(dict(
            ax=ax, ay=ay,
            x=x0 + 0.85 * (x1 - x0),
            y=y0 + 0.85 * (y1 - y0),
            xref='x', yref='y',
            axref='x', ayref='y',
            showarrow=True,
            arrowhead=2,
            arrowsize=1.5,
            arrowwidth=2,
            arrowcolor='#555'
        ))

    # Create node trace
    node_x = [pos[node][0] for node in G.nodes()]
    node_y = [pos[node][1] for node in G.nodes()]

    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        hoverinfo='text',
        text=names,
        textposition='top center',
        marker=dict(
            size=30,
            color=node_colors,
            line=dict(width=2, color='white')
        )
    )

    # Create hover text
    hover_text = []
    for node in G.nodes():
        gives_to = names[permutation[node]]
        hover_text.append(f"{names[node]}<br>Gives to: {gives_to}")
    node_trace.hovertext = hover_text

    fig = go.Figure(data=[edge_trace, node_trace])

    fig.update_layout(
        title=dict(
            text=f"{title}<br><sub>{len(cycles)} cycle(s): {', '.join(str(len(c)) for c in cycles)} people each</sub>",
            font=dict(size=18)
        ),
        showlegend=False,
        hovermode='closest',
        annotations=annotations,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        template='plotly_white',
        width=800,
        height=700
    )

    return fig


def find_example_graphs(n: int, num_searches: int = 1000) -> Tuple[List[int], List[int]]:
    """
    Find example derangements: one with single cycle, one with multiple cycles.

    Args:
        n: Number of people
        num_searches: Maximum attempts to find examples

    Returns:
        Tuple of (single_cycle_example, multi_cycle_example)
    """
    single_cycle = None
    multi_cycle = None

    for _ in range(num_searches):
        d = generate_derangement(n)
        cycles = find_cycles(d)

        if len(cycles) == 1 and single_cycle is None:
            single_cycle = d
        elif len(cycles) > 1 and multi_cycle is None:
            multi_cycle = d

        if single_cycle is not None and multi_cycle is not None:
            break

    return single_cycle, multi_cycle


def main():
    parser = argparse.ArgumentParser(
        description='Simulate Christmas gift exchange and analyze cycle structure'
    )
    parser.add_argument(
        '-m', '--max-n', type=int, default=30,
        help='Maximum number of people to simulate (default: 30)'
    )
    parser.add_argument(
        '-t', '--trials', type=int, default=10000,
        help='Number of Monte Carlo trials per N (default: 10000)'
    )
    parser.add_argument(
        '--example-size', type=int, default=8,
        help='Size of example network graphs (default: 8)'
    )
    parser.add_argument(
        '--no-show', action='store_true',
        help='Save plots to files instead of showing them'
    )

    args = parser.parse_args()

    print("=" * 60)
    print("Christmas Gift Exchange Graph Simulation")
    print("=" * 60)
    print(f"\nRunning simulation for N = 2 to {args.max_n}")
    print(f"Monte Carlo trials per N: {args.trials}\n")

    # Run simulation
    results = run_full_simulation(args.max_n, args.trials)

    print("\n" + "=" * 60)
    print("Generating Visualizations")
    print("=" * 60)

    # Create plots
    print("\n1. Mean components vs N...")
    fig_mean = plot_mean_components(results)

    print("2. Component count distribution...")
    fig_comp_dist = plot_component_distribution(results)

    print("3. Cycle size distribution...")
    fig_size_dist = plot_cycle_size_distribution(results)

    print("4. Heatmap of cycle probabilities...")
    fig_heatmap = plot_heatmap_components(results)

    # Generate example network graphs
    print(f"\n5. Finding example graphs with N = {args.example_size}...")
    single_cycle, multi_cycle = find_example_graphs(args.example_size)

    # Generate names for the example
    base_names = ["Alice", "Bob", "Carol", "Dave", "Eve", "Frank", "Grace", "Henry",
                  "Ivy", "Jack", "Kate", "Leo", "Mary", "Nick", "Olive", "Paul",
                  "Quinn", "Rose", "Sam", "Tina", "Uma", "Vic", "Wendy", "Xander",
                  "Yara", "Zach"]
    if args.example_size <= len(base_names):
        christmas_names = base_names[:args.example_size]
    else:
        # Generate generic names for larger sizes
        christmas_names = [f"P{i+1}" for i in range(args.example_size)]

    fig_single = None
    fig_multi = None

    if single_cycle:
        print("   - Creating single-cycle network visualization...")
        fig_single = plot_network_graph(
            single_cycle,
            "Single Cycle Gift Exchange",
            christmas_names
        )
    else:
        print("   - Could not find single-cycle example")

    if multi_cycle:
        print("   - Creating multi-cycle network visualization...")
        fig_multi = plot_network_graph(
            multi_cycle,
            "Multiple Cycles Gift Exchange",
            christmas_names
        )
    else:
        print("   - Could not find multi-cycle example")

    # Save or show plots
    if args.no_show:
        print("\nSaving plots to files...")
        fig_mean.write_html("mean_components.html")
        fig_comp_dist.write_html("component_distribution.html")
        fig_size_dist.write_html("cycle_size_distribution.html")
        fig_heatmap.write_html("cycle_heatmap.html")
        if fig_single:
            fig_single.write_html("single_cycle_example.html")
        if fig_multi:
            fig_multi.write_html("multi_cycle_example.html")
        print("Done! HTML files saved in current directory.")
    else:
        print("\nOpening plots in browser...")
        fig_mean.show()
        fig_comp_dist.show()
        fig_size_dist.show()
        fig_heatmap.show()
        if fig_single:
            fig_single.show()
        if fig_multi:
            fig_multi.show()

    # Print summary statistics
    print("\n" + "=" * 60)
    print("Summary Statistics")
    print("=" * 60)
    print(f"\n{'N':<6} {'Mean Cycles':<14} {'Std Dev':<10} {'P(1 cycle)':<12}")
    print("-" * 44)
    for r in results:
        p_single = r['component_distribution'].get(1, 0) / sum(r['component_distribution'].values())
        print(f"{r['n']:<6} {r['mean_components']:<14.3f} {r['std_components']:<10.3f} {p_single:<12.3f}")

    print("\n" + "=" * 60)
    print("Theoretical Notes")
    print("=" * 60)
    print("""
For random permutations, the expected number of cycles is the
harmonic number H_n = 1 + 1/2 + 1/3 + ... + 1/n ≈ ln(n) + γ
where γ ≈ 0.5772 is the Euler-Mascheroni constant.

For derangements (no fixed points), the exact expected value is:

  E[cycles] = Σ_{k=2}^{n} C(n,k) · (k-1)! · D_{n-k} / D_n

where D_m is the subfactorial (number of derangements of m elements).
This converges to H_n - 1 for large n.
""")

    # Print comparison of simulated vs theoretical
    print("=" * 60)
    print("Simulated vs Exact Theoretical")
    print("=" * 60)
    print(f"\n{'N':<6} {'Simulated':<12} {'Exact Theory':<14} {'Difference':<12}")
    print("-" * 46)
    for r in results:
        exact = expected_cycles_derangement(r['n'])
        diff = r['mean_components'] - exact
        print(f"{r['n']:<6} {r['mean_components']:<12.4f} {exact:<14.4f} {diff:+.4f}")


if __name__ == "__main__":
    main()
