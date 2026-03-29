#!/usr/bin/env python3
"""Web crawler: URL frontier, robots.txt, link extraction, page rank."""
import sys, re, hashlib
from collections import defaultdict, deque

class Page:
    def __init__(self, url, content, links=None):
        self.url,self.content = url,content; self.links = links or []

class RobotsParser:
    def __init__(self):  self.rules = defaultdict(list)
    def parse(self, text):
        agent = "*"
        for line in text.split("\n"):
            line = line.strip()
            if line.lower().startswith("user-agent:"): agent = line.split(":")[1].strip()
            elif line.lower().startswith("disallow:"): self.rules[agent].append(line.split(":")[1].strip())
    def allowed(self, url, agent="*"):
        for rule in self.rules.get(agent, []) + self.rules.get("*", []):
            if rule and url.startswith(rule): return False
        return True

class Crawler:
    def __init__(self, max_pages=100):
        self.max = max_pages; self.visited = set(); self.frontier = deque()
        self.pages = {}; self.links = defaultdict(set); self.robots = RobotsParser()
    def add_seed(self, url): self.frontier.append(url)
    def crawl(self, web):
        while self.frontier and len(self.visited) < self.max:
            url = self.frontier.popleft()
            if url in self.visited: continue
            if not self.robots.allowed(url): continue
            page = web.get(url)
            if not page: continue
            self.visited.add(url); self.pages[url] = page
            for link in page.links:
                self.links[url].add(link)
                if link not in self.visited: self.frontier.append(link)
    def pagerank(self, damping=0.85, iterations=20):
        urls = list(self.visited); n = len(urls)
        rank = {u: 1/n for u in urls}
        for _ in range(iterations):
            new_rank = {}
            for url in urls:
                incoming = sum(rank[u]/len(self.links[u]) for u in urls if url in self.links[u] and self.links[u])
                new_rank[url] = (1-damping)/n + damping*incoming
            rank = new_rank
        return rank

def main():
    web = {
        "/": Page("/", "Home page", ["/about","/blog","/contact"]),
        "/about": Page("/about", "About us", ["/"]),
        "/blog": Page("/blog", "Blog index", ["/blog/post1","/blog/post2","/"]),
        "/blog/post1": Page("/blog/post1", "First post about Python", ["/blog","/about"]),
        "/blog/post2": Page("/blog/post2", "Second post about Rust", ["/blog"]),
        "/contact": Page("/contact", "Contact form", ["/"]),
    }
    crawler = Crawler(); crawler.add_seed("/"); crawler.crawl(web)
    print(f"  Crawled {len(crawler.visited)} pages")
    ranks = crawler.pagerank()
    for url, rank in sorted(ranks.items(), key=lambda x: x[1], reverse=True):
        print(f"  {rank:.4f} {url}")

if __name__ == "__main__": main()
