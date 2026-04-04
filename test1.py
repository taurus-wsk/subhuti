from subhuti.agent.code_agent import CodeAgent

if __name__ == "__main__":
    agent = CodeAgent()
    # agent.run()
    result = agent.run("帮我创建golang demo项目")
    print(result)
