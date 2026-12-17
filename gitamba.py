#!/usr/bin/env python3
# ============================================================
# GIT Amba
# MAS KA01NQ LOH YA
# ============================================================

import os
import shutil
import signal
import subprocess
import sys

# COLORS
RED = "\033[1;31m"
GREEN = "\033[1;32m"
YELLOW = "\033[1;33m"
CYAN = "\033[1;36m"
BLUE = "\033[1;34m"
WHITE = "\033[1;37m"
GRAY = "\033[0;37m"
RESET = "\033[0m"

REPO = ""
SELECTED_COMMIT = ""

def git(*args, check=True):
    result = subprocess.run(
        ["git", "-C", REPO, *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    if check and result.returncode != 0:
        raise RuntimeError(
            result.stderr.decode(errors="replace").strip()
        )

    return result


def git_text(*args, check=True):
    return git(*args, check=check).stdout.decode(
        errors="replace"
    )


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def header():
    clear()

    print(RED + r"""
   ██████╗ ██╗████████╗
  ██╔════╝ ██║╚══██╔══╝
  ██║  ███╗██║   ██║
  ██║   ██║██║   ██║
  ╚██████╔╝██║   ██║
   ╚═════╝ ╚═╝   ╚═╝

  █████╗ ███╗   ███╗██████╗  █████╗
 ██╔══██╗████╗ ████║██╔══██╗██╔══██╗
 ███████║██╔████╔██║██████╔╝███████║
 ██╔══██║██║╚██╔╝██║██╔══██╗██╔══██║
 ██║  ██║██║ ╚═╝ ██║██████╔╝██║  ██║
 ╚═╝  ╚═╝╚═╝     ╚═╝╚═════╝ ╚═╝  ╚═╝
""" + RESET)

    print(YELLOW + "             GIT Amba" + RESET)
    print(GRAY + "    Interactive Git Repository Explorer" + RESET)
    print(WHITE + "    Python Edition" + RESET)
    print(BLUE + f"    Repository: {REPO}" + RESET)
    print(CYAN + "=" * 60 + RESET)


def error(message):
    print(RED + f"[!] {message}" + RESET)


def success(message):
    print(GREEN + f"[+] {message}" + RESET)


def pause():
    input("\nPress Enter to continue...")


def pager(data):
    """Display output using less when available."""
    if not isinstance(data, bytes):
        data = data.encode()

    less = shutil.which("less")

    if not less:
        sys.stdout.flush()
        sys.stdout.buffer.write(data)
        sys.stdout.buffer.flush()
        return

    old_handler = signal.signal(signal.SIGINT, lambda *_: None)

    try:
        subprocess.run([less, "-R"], input=data)
    finally:
        signal.signal(signal.SIGINT, old_handler)


def init_repo(path="."):
    global REPO

    if not shutil.which("git"):
        raise RuntimeError("Git is not installed.")

    result = subprocess.run(
        ["git", "-C", path, "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        errors="replace"
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Invalid Git repository: {path}\n{result.stderr.strip()}"
        )

    REPO = result.stdout.rstrip("\r\n")


def select_commit():
    global SELECTED_COMMIT

    while True:
        header()

        print(YELLOW + "\n  COMMIT HISTORY" + RESET)
        print(CYAN + "-" * 60 + RESET)

        output = git_text(
            "log", "HEAD",
            "--date=short",
            "--format=%H%x09%ad%x09%s",
            check=False
        )

        commits = []

        for line in output.split("\n"):
            parts = line.split("\t", 2)

            if len(parts) == 3:
                commits.append(parts)

        if not commits:
            error("No commits found.")
            pause()
            return False

        for i, (_, date, subject) in enumerate(commits, 1):
            print(
                f" {GREEN}[{i}]{RESET} "
                f"{date} - {subject}"
            )

        print(CYAN + "-" * 60 + RESET)
        print("\nEnter commit number or commit hash.")
        print(RED + "q = Exit" + RESET)

        choice = input("\ngitamba> ").strip()

        if choice.lower() == "q":
            sys.exit(0)

        if not choice:
            continue

        if choice.isdecimal() and 1 <= int(choice) <= len(commits):
            SELECTED_COMMIT = commits[int(choice) - 1][0]
            return True

        result = git(
            "rev-parse", "--verify",
            f"{choice}^{{commit}}",
            check=False
        )

        if result.returncode == 0:
            SELECTED_COMMIT = result.stdout.decode().strip()
            return True

        error("Invalid commit number or hash.")
        pause()


def show_commit_info():
    header()

    info = git_text(
        "show", "-s",
        "--format=%H%n%an%n%ae%n%ai%n%s",
        SELECTED_COMMIT
    ).split("\n")

    if len(info) < 5:
        error("Unable to read commit information.")
        return

    print(YELLOW + "\n  COMMIT INFORMATION" + RESET)
    print(CYAN + "-" * 60 + RESET)

    print(f" Hash:     {info[0]}")
    print(f" Author:   {info[1]} <{info[2]}>")
    print(f" Date:     {info[3]}")
    print(f" Subject:  {info[4]}")

    print(CYAN + "-" * 60 + RESET)


def view_file(filepath):
    header()

    print(YELLOW + "  FILE VIEWER" + RESET)
    print(CYAN + "-" * 60 + RESET)
    shown = os.fsencode(filepath).decode(errors="replace")
    print(f" File: {shown}")
    print(f" Commit: {SELECTED_COMMIT[:12]}\n")

    target = f"{SELECTED_COMMIT}:{filepath}"

    result = git("cat-file", "-e", target, check=False)

    if result.returncode != 0:
        error("File not found.")
        pause()
        return

    file_type = git_text(
        "cat-file", "-t", target
    ).strip()

    if file_type != "blob":
        error("Not a regular file.")
        pause()
        return

    content = git(
        "show", target
    ).stdout

    pager(content)
    pause()


def browse_files():
    current_path = ""

    while True:
        header()

        print(YELLOW + "  SNAPSHOT TREE BROWSER" + RESET)
        print(CYAN + "-" * 60 + RESET)
        print(f" Commit: {GREEN}{SELECTED_COMMIT[:12]}{RESET}")
        print(f" Path:   {BLUE}/{current_path}{RESET}\n")

        tree_target = (
            f"{SELECTED_COMMIT}:{current_path}"
            if current_path else SELECTED_COMMIT
        )

        result = git(
            "ls-tree", "-z", tree_target,
            check=False
        )

        if result.returncode != 0:
            error("Unable to read directory.")
            pause()
            return

        entries = []

        for record in result.stdout.split(b"\0"):
            if not record:
                continue

            metadata, name = record.split(b"\t", 1)
            fields = metadata.decode().split()

            if len(fields) < 3:
                continue

            obj_type = fields[1]
            filename = os.fsdecode(name)

            entries.append((filename, obj_type))

        if current_path:
            print(f" {YELLOW}[0]{RESET} .. (Parent directory)")
        else:
            print(f" {YELLOW}[0]{RESET} Return to menu")

        for i, (name, obj_type) in enumerate(entries, 1):
            shown = os.fsencode(name).decode(errors="replace")

            if obj_type == "tree":
                print(f" {BLUE}[{i}] [DIR] {shown}{RESET}")
            elif obj_type == "commit":
                print(f" {YELLOW}[{i}] [SUBMODULE] {shown}{RESET}")
            else:
                print(f" {GREEN}[{i}] [FILE] {shown}{RESET}")

        print(CYAN + "-" * 60 + RESET)

        choice = input("browse> ").strip()

        if choice == "0":
            if not current_path:
                return

            current_path = (
                current_path.rsplit("/", 1)[0]
                if "/" in current_path else ""
            )
            continue

        if not choice.isdecimal():
            error("Invalid input.")
            pause()
            continue

        index = int(choice) - 1

        if not 0 <= index < len(entries):
            error("Invalid selection.")
            pause()
            continue

        name, obj_type = entries[index]
        path = f"{current_path}/{name}" if current_path else name

        if obj_type == "tree":
            current_path = path
        elif obj_type == "commit":
            error("Submodule: isinya ada di repository terpisah.")
            pause()
        else:
            view_file(path)


def show_parents():
    header()

    print(YELLOW + "  PARENT COMMITS" + RESET)
    print(CYAN + "-" * 60 + RESET)

    parents = git_text(
        "show", "-s",
        "--format=%P",
        SELECTED_COMMIT
    ).strip().split()

    if not parents:
        print("This commit has no parent.")
    else:
        for parent in parents:
            print(
                git_text(
                    "show", "-s",
                    "--format=Hash: %H%nDate: %ai%nAuthor: %an%nSubject: %s",
                    parent
                )
            )
            print()

    pause()


def show_history():
    header()

    print(YELLOW + "  COMMIT HISTORY" + RESET)
    print(CYAN + "-" * 60 + RESET)

    history = git(
        "log", SELECTED_COMMIT,
        "--date=short",
        "--format=%C(always,cyan)%h%C(always,reset) | %ad | %an | %s"
    ).stdout

    pager(history)
    pause()


def search_files():
    header()

    print(YELLOW + "  FILE SEARCH" + RESET)
    print(CYAN + "-" * 60 + RESET)

    keyword = input("Filename keyword: ").strip()

    if not keyword:
        return

    result = git(
        "ls-tree", "-r", "-z", "--name-only",
        SELECTED_COMMIT
    )

    files = result.stdout.decode(
        errors="replace"
    ).split("\0")

    matches = [
        filename for filename in files
        if filename and keyword.casefold() in filename.casefold()
    ]

    if matches:
        for filename in matches:
            print(GREEN + filename + RESET)
    else:
        print("No matching files found.")

    pause()


def show_diff():
    header()

    print(YELLOW + "  COMMIT DIFF" + RESET)
    print(CYAN + "-" * 60 + RESET)

    parent = git(
        "rev-parse", "--verify",
        f"{SELECTED_COMMIT}^1",
        check=False
    )

    if parent.returncode != 0:
        error("This commit has no parent.")
        pause()
        return

    parent_hash = parent.stdout.decode().strip()

    print(f" Parent: {parent_hash}")
    print(f" Commit: {SELECTED_COMMIT}\n")

    stat = git_text(
        "diff", "--stat",
        parent_hash, SELECTED_COMMIT
    )

    print(stat)

    answer = input("\nShow full diff? (y/N): ").strip()

    if answer.lower() == "y":
        diff = git(
            "diff", "--color=always",
            parent_hash,
            SELECTED_COMMIT
        ).stdout

        pager(diff)

    pause()


def object_inspector():
    header()

    print(YELLOW + "  OBJECT INSPECTOR" + RESET)
    print(CYAN + "-" * 60 + RESET)

    obj = input("Enter Git object hash: ").strip()

    if not obj:
        return

    obj_type = git(
        "cat-file", "-t", obj,
        check=False
    )

    if obj_type.returncode != 0:
        error("Object not found.")
        pause()
        return

    obj_type = obj_type.stdout.decode().strip()

    size = git_text(
        "cat-file", "-s", obj
    ).strip()

    print(f"\n Type: {obj_type}")
    print(f" Size: {size} bytes")

    answer = input(
        "\nDisplay object content? (y/N): "
    ).strip()

    if answer.lower() == "y":
        content = git(
            "cat-file", "-p", obj
        ).stdout

        pager(content)

    pause()


def snapshot_menu():
    global SELECTED_COMMIT

    while True:
        show_commit_info()

        print(YELLOW + "\n  MAIN MENU" + RESET)
        print()
        print(f" {CYAN}[1]{RESET} Browse TREE")
        print(f" {CYAN}[2]{RESET} Parent commits")
        print(f" {CYAN}[3]{RESET} Commit history")
        print(f" {CYAN}[4]{RESET} Search files")
        print(f" {CYAN}[5]{RESET} View commit DIFF")
        print(f" {CYAN}[6]{RESET} Object inspector")
        print(f" {CYAN}[7]{RESET} Refresh HEAD")
        print(f" {CYAN}[8]{RESET} Select another commit")
        print(f" {RED}[0]{RESET} Exit")

        print(CYAN + "=" * 60 + RESET)

        choice = input("gitamba> ").strip()

        try:
            if choice == "1":
                browse_files()
            elif choice == "2":
                show_parents()
            elif choice == "3":
                show_history()
            elif choice == "4":
                search_files()
            elif choice == "5":
                show_diff()
            elif choice == "6":
                object_inspector()
            elif choice == "7":
                SELECTED_COMMIT = git_text(
                    "rev-parse", "HEAD"
                ).strip()
                success("HEAD refreshed.")
                pause()
            elif choice == "8":
                return
            elif choice == "0":
                sys.exit(0)
            else:
                error("Invalid option.")
                pause()

        except (RuntimeError, OSError) as exc:
            error(str(exc))
            pause()


def main():
    try:
        path = sys.argv[1] if len(sys.argv) > 1 else "."
        init_repo(path)

        while True:
            if select_commit():
                snapshot_menu()
            else:
                return

    except (KeyboardInterrupt, EOFError):
        print("\nExiting GIT Amba...")
        sys.exit(0)

    except (RuntimeError, OSError) as exc:
        error(str(exc))
        sys.exit(1)


if __name__ == "__main__":
    main()
