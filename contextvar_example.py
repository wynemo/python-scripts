"""
ContextVar 示例 - 演示如何存入和获取上下文变量

ContextVar 用于在异步代码中存储上下文相关的数据，
它在不同的执行上下文中保持独立的值。
"""

import asyncio
from contextvars import ContextVar

# 创建 ContextVar 实例
# 第一个参数是变量名（用于调试），第二个参数是可选的默认值
user_id: ContextVar[str] = ContextVar('user_id', default='anonymous')
request_id: ContextVar[str] = ContextVar('request_id')
counter: ContextVar[int] = ContextVar('counter', default=0)


async def process_request(user: str, req_id: str):
    """模拟处理请求的函数"""

    # 存入变量 - 使用 set() 方法
    user_id.set(user)
    request_id.set(req_id)
    counter.set(1)

    print(f"[{req_id}] 开始处理请求")

    # 获取变量 - 使用 get() 方法
    current_user = user_id.get()
    current_req_id = request_id.get()
    current_counter = counter.get()

    print(f"[{current_req_id}] 当前用户: {current_user}")
    print(f"[{current_req_id}] 计数器: {current_counter}")

    # 模拟异步操作
    await asyncio.sleep(0.5)

    # 更新计数器
    counter.set(counter.get() + 1)

    # 调用其他函数，它们会自动继承当前的上下文
    await do_some_work()

    print(f"[{request_id.get()}] 请求处理完成\n")


async def do_some_work():
    """这个函数会自动继承调用者的上下文"""
    # 直接获取变量，不需要传参
    current_user = user_id.get()
    current_req_id = request_id.get()
    current_counter = counter.get()

    print(f"[{current_req_id}] do_some_work 中的用户: {current_user}")
    print(f"[{current_req_id}] do_some_work 中的计数器: {current_counter}")

    # 再次更新计数器
    counter.set(counter.get() + 1)


async def main():
    """主函数 - 并发处理多个请求"""
    print("=== ContextVar 使用示例 ===\n")

    # 演示默认值
    print(f"初始 user_id 默认值: {user_id.get()}")

    # 获取没有默认值的变量会抛出 LookupError
    try:
        request_id.get()
    except LookupError:
        print("request_id 没有设置值，也没有默认值，抛出 LookupError\n")

    # 使用 get(default) 提供临时默认值
    print(f"使用临时默认值: {request_id.get('temp-default')}\n")

    print("=== 并发处理多个请求 ===\n")

    # 并发处理多个请求，每个请求有自己独立的上下文
    await asyncio.gather(
        process_request("Alice", "REQ-001"),
        process_request("Bob", "REQ-002"),
        process_request("Charlie", "REQ-003"),
    )

    # 主函数的上下文不受影响
    print(f"主函数中的 user_id: {user_id.get()}")


def synchronous_example():
    """同步代码中使用 ContextVar 的示例"""
    print("\n=== 同步代码示例 ===\n")

    # 存入变量
    user_id.set("SyncUser")
    counter.set(100)

    # 获取变量
    print(f"同步代码中的 user_id: {user_id.get()}")
    print(f"同步代码中的 counter: {counter.get()}")

    # 使用 token 来保存和恢复旧值
    token = user_id.set("TemporaryUser")
    print(f"临时修改后的 user_id: {user_id.get()}")

    # 使用 token 恢复旧值
    user_id.reset(token)
    print(f"恢复后的 user_id: {user_id.get()}")


if __name__ == "__main__":
    # 运行异步示例
    asyncio.run(main())

    # 运行同步示例
    synchronous_example()
