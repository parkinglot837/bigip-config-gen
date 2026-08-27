#!/usr/bin/env python3
"""
BIG-IP Configuration Artifact Generator
Generates structured JSON configuration files containing Virtual Servers, Pools,
and Nodes for load and stress testing BIG-IP monitoring/logging integrations.
"""

import argparse
import ipaddress
import json
import os
import sys

def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate BIG-IP Virtual Servers, Pools, and Nodes configuration artifact JSON."
    )
    parser.add_argument(
        "-n", "--name", required=True, help="Base identifier prefix (e.g., test01)"
    )
    parser.add_argument(
        "-c", "--num", type=int, default=10, help="Number of Virtual Servers to generate (default: 10)"
    )
    parser.add_argument(
        "--vs-base-ip", default="10.1.10.50", help="Starting Virtual IP address (default: 10.1.10.50)"
    )
    parser.add_argument(
        "--node-base-ip", default="10.1.20.50", help="Starting Node IP address (default: 10.1.20.50)"
    )
    parser.add_argument(
        "--nodes-per-pool", type=int, default=2, help="Number of nodes per pool (default: 2)"
    )
    parser.add_argument(
        "--vs-port", type=int, default=80, help="Virtual Server destination port (default: 80)"
    )
    parser.add_argument(
        "--node-port", type=int, default=80, help="Node member port (default: 80)"
    )
    parser.add_argument(
        "--partition", default="Common", help="BIG-IP target partition (default: Common)"
    )
    parser.add_argument(
        "-o", "--output", help="Output JSON artifact file path (default: bigip_config_<name>.json)"
    )
    return parser.parse_args()

def generate_config(args):
    prefix = args.name
    count = args.num
    partition = args.partition
    
    try:
        vs_start_ip = ipaddress.IPv4Address(args.vs_base_ip)
    except ValueError as e:
        sys.exit(f"Error: Invalid VS base IP '{args.vs_base_ip}': {e}")
        
    try:
        node_start_ip = ipaddress.IPv4Address(args.node_base_ip)
    except ValueError as e:
        sys.exit(f"Error: Invalid Node base IP '{args.node_base_ip}': {e}")
        
    nodes_per_pool = args.nodes_per_pool
    total_nodes_needed = count * nodes_per_pool
    
    pad_width = max(4, len(str(count)))
    
    nodes = []
    pools = []
    virtual_servers = []
    
    # 1. Generate Nodes
    for i in range(total_nodes_needed):
        node_idx = i + 1
        node_ip = str(node_start_ip + i)
        node_name = f"node_{prefix}_{node_idx:0{pad_width}d}"
        nodes.append({
            "name": node_name,
            "partition": partition,
            "address": node_ip,
            "monitor": "none"
        })
        
    # 2. Generate Pools and Virtual Servers
    for i in range(count):
        idx = i + 1
        suffix = f"{idx:0{pad_width}d}"
        
        vs_ip = str(vs_start_ip + i)
        vs_name = f"vs_{prefix}_{suffix}"
        pool_name = f"pool_{prefix}_{suffix}"
        
        # Determine member nodes for this pool
        member_nodes = nodes[i * nodes_per_pool : (i + 1) * nodes_per_pool]
        pool_members = []
        for m_node in member_nodes:
            pool_members.append({
                "name": f"{m_node['name']}:{args.node_port}",
                "partition": partition,
                "address": m_node["address"],
                "node_name": m_node["name"]
            })
            
        pools.append({
            "name": pool_name,
            "partition": partition,
            "loadBalancingMode": "round-robin",
            "monitor": "none",
            "members": pool_members
        })
        
        virtual_servers.append({
            "name": vs_name,
            "partition": partition,
            "destination": f"/{partition}/{vs_ip}:{args.vs_port}",
            "ipProtocol": "tcp",
            "pool": f"/{partition}/{pool_name}",
            "profiles": [
                {"name": "http", "partition": "Common"},
                {"name": "tcp", "partition": "Common"}
            ],
            "sourceAddressTranslation": {
                "type": "automap"
            }
        })
        
    config_data = {
        "metadata": {
            "prefix": prefix,
            "count": count,
            "partition": partition,
            "total_nodes": len(nodes),
            "total_pools": len(pools),
            "total_virtual_servers": len(virtual_servers),
            "vs_base_ip": args.vs_base_ip,
            "node_base_ip": args.node_base_ip,
            "vs_port": args.vs_port,
            "node_port": args.node_port,
            "nodes_per_pool": nodes_per_pool
        },
        "nodes": nodes,
        "pools": pools,
        "virtual_servers": virtual_servers
    }
    
    output_filename = args.output or f"bigip_config_{prefix}.json"
    with open(output_filename, "w", encoding="utf-8") as f:
        json.dump(config_data, f, indent=2)
        
    print(f"Successfully generated configuration artifact: {output_filename}")
    print(f"Summary:")
    print(f"  - Prefix:             {prefix}")
    print(f"  - Virtual Servers:    {len(virtual_servers)} ({virtual_servers[0]['name']} ... {virtual_servers[-1]['name']})")
    print(f"  - VIP IP Range:       {vs_start_ip} -> {str(vs_start_ip + count - 1)}")
    print(f"  - Pools:              {len(pools)} ({pools[0]['name']} ... {pools[-1]['name']})")
    print(f"  - Nodes:              {len(nodes)} ({nodes[0]['name']} ... {nodes[-1]['name']})")
    print(f"  - Node IP Range:      {node_start_ip} -> {str(node_start_ip + total_nodes_needed - 1)}")
    print(f"  - HTTP Profile:       http (built-in)")
    print(f"  - SNAT:               automap")
    print(f"  - Health Checks:      none")
    return output_filename

if __name__ == "__main__":
    args = parse_args()
    generate_config(args)
