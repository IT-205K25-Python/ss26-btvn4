"""
================================================================================
(1) PHÂN TÍCH THIẾT KẾ HỆ THỐNG (SYSTEM DESIGN DOCUMENT)
================================================================================
1. Abstract Base Class (Lớp trừu tượng Equipment):
- Đóng vai trò là một "bản hợp đồng" (contract) hoặc khuôn mẫu cốt lõi cho mọi
  vật phẩm có thể trang bị.
- Việc sử dụng `@abstractmethod` cho `calculate_total_damage()` đảm bảo nguyên
  tắc "Fail Fast". Nếu một lập trình viên "hậu bối" tạo thêm lớp `Bow` (Cung tên)
  mà quên viết công thức tính sát thương, chương trình sẽ báo lỗi ngay lúc khởi
  tạo đối tượng, thay vì đợi đến lúc mang vào trận đấu mới bị crash.

2. Multiple Inheritance & MRO (Đa kế thừa trong MagicSword):
- Thứ tự phân giải phương thức (Method Resolution Order - MRO) của MagicSword là:
  MagicSword -> Weapon -> Equipment -> ABC -> MagicMixin -> object
- Để đảm bảo cả thuộc tính vật lý và phép thuật đều được cấp phát đúng cách mà
  không phụ thuộc vào sự phức tạp của hàm `super()` trong đa kế thừa, hàm
  `__init__` của MagicSword sẽ gọi trực tiếp định danh của từng lớp cha:
  + Weapon.__init__(self, name, base_damage, upgrade_level)
  + MagicMixin.__init__(self, magic_power)

3. Polymorphism (Tính Đa hình ở Chức năng 1):
- Khi vòng lặp duyệt qua danh sách `inventory`, máy chủ không cần dùng lệnh
  `isinstance` hay `if/else` để kiểm tra xem item đó là Weapon hay MagicSword.
- Nhờ Đa hình và Duck Typing, hệ thống chỉ cần gọi `item.calculate_total_damage()`.
  Mỗi đối tượng sẽ tự động áp dụng đúng công thức (vật lý hoặc hỗn hợp phép)
  được định nghĩa bên trong class của nó.

4. Operator Overloading (Nạp chồng toán tử dung hợp __add__):
- Pseudocode cho hàm __add__ bên trong lớp Weapon:
    def __add__(self, other):
        IF not isinstance(other, Equipment):
            RAISE TypeError("Chỉ có thể dung hợp/so sánh giữa các trang bị!")

        new_name = "Fusion(" + self.name + " + " + other.name + ")"
        new_base_damage = self.base_damage + other.base_damage
        new_upgrade_level = self.upgrade_level + other.upgrade_level

        RETURN Weapon(new_name, new_base_damage, new_upgrade_level)
================================================================================
"""

from abc import ABC, abstractmethod

# ------------------------------------------------------------------------------
# CLASS DESIGN
# ------------------------------------------------------------------------------


class Equipment(ABC):
    @abstractmethod
    def calculate_total_damage(self):
        """Khuôn mẫu bắt buộc mọi vũ khí phải có công thức tính sát thương"""
        pass


class Weapon(Equipment):
    def __init__(self, name, base_damage, upgrade_level=0):
        self.name = name.title()
        self.base_damage = base_damage
        self.upgrade_level = upgrade_level

    def calculate_total_damage(self):
        return self.base_damage + (self.upgrade_level * 10)

    def __gt__(self, other):
        if not isinstance(other, Equipment):
            raise TypeError("Chi co the dung hop/so sanh giua cac trang bi!")
        return self.calculate_total_damage() > other.calculate_total_damage()

    def __add__(self, other):
        if not isinstance(other, Weapon):
            raise TypeError("Can only fuse weapons!")

        new_name = f"Fusion({self.name} + {other.name})"
        new_base_damage = self.base_damage + other.base_damage
        new_upgrade_level = self.upgrade_level + other.upgrade_level

        return Weapon(new_name, new_base_damage, new_upgrade_level)


class MagicMixin:
    def __init__(self, magic_power):
        self.magic_power = magic_power

    def cast_glow(self):
        print(f"Vu khi phat sang voi suc manh ma thuat {self.magic_power}!")


class MagicSword(Weapon, MagicMixin):
    def __init__(self, name, base_damage, upgrade_level, magic_power):
        # Gọi trực tiếp hàm khởi tạo của các lớp cha để đảm bảo MRO hoạt động đúng
        Weapon.__init__(self, name, base_damage, upgrade_level)
        MagicMixin.__init__(self, magic_power)

    def calculate_total_damage(self):
        # Sát thương gốc + (cấp * 10) + Sức mạnh phép thuật
        return super().calculate_total_damage() + self.magic_power


# ------------------------------------------------------------------------------
# MAIN SYSTEM LOGIC
# ------------------------------------------------------------------------------


def get_positive_int(prompt_msg):
    """Helper function để bắt bẫy nhập số âm hoặc bằng 0"""
    while True:
        try:
            val = int(input(prompt_msg))
            if val <= 0:
                print("Gia tri phai lon hon 0!")
            else:
                return val
        except ValueError:
            print("Vui long nhap mot so nguyen hop le!")


def main():
    inventory = []

    while True:
        print("\n===== LO REN VU KHI RIKKEI STUDIOS ===================")
        print("1. Xem kho vu khi & Sat thuong tong")
        print("2. Ren Vu khi Vat ly (Tao Weapon)")
        print("3. Ren Kiem Ma Thuat (Tao MagicSword)")
        print("4. Tham dinh vu khi (So sanh lon hon)")
        print("5. Dung hop vu khi (Cong don cap do)")
        print("6. Thoat game")
        print("======================================================")

        choice = input("Chon chuc nang (1-6): ")

        if choice == "1":
            print("\n--- KHO VU KHI CUA NGUOI CHOI ---")
            if not inventory:
                print("Kho vu khi hien dang trong.")
                print("Vui long ren vu khi bang Chuc nang 2 hoac Chuc nang 3.")
            else:
                print(
                    f"{'STT':<4} | {'Ten vu khi':<30} | {'Loai':<15} | {'Cap':<5} | {'Sat thuong tong'}"
                )
                print("-" * 80)
                for idx, item in enumerate(inventory, 1):
                    item_type = item.__class__.__name__
                    # Tính đa hình: Tự động gọi đúng hàm calculate_total_damage của từng class
                    total_dmg = item.calculate_total_damage()
                    print(
                        f"{idx:<4} | {item.name:<30} | {item_type:<15} | {item.upgrade_level:<5} | {total_dmg}"
                    )

        elif choice == "2":
            print("\n--- REN VU KHI VAT LY ---")
            name = input("Nhap ten vu khi: ")
            base_dmg = get_positive_int("Nhap sat thuong goc: ")
            upgrade_lvl = get_positive_int("Nhap cap cuong hoa: ")

            new_weapon = Weapon(name, base_dmg, upgrade_lvl)
            inventory.append(new_weapon)

            print("\n>> Ren vu khi vat ly thanh cong!")
            print(f"Ten vu khi: {new_weapon.name}")
            print(f"Loai: Weapon")
            print(f"Cap cuong hoa: {new_weapon.upgrade_level}")
            print(f"Sat thuong tong: {new_weapon.calculate_total_damage()}")

        elif choice == "3":
            print("\n--- REN KIEM MA THUAT ---")
            name = input("Nhap ten kiem ma thuat: ")
            base_dmg = get_positive_int("Nhap sat thuong goc: ")
            upgrade_lvl = get_positive_int("Nhap cap cuong hoa: ")
            magic_power = get_positive_int("Nhap suc manh phep thuat: ")

            new_magic_sword = MagicSword(name, base_dmg, upgrade_lvl, magic_power)
            inventory.append(new_magic_sword)

            total_dmg = new_magic_sword.calculate_total_damage()
            physical_dmg = new_magic_sword.base_damage + (
                new_magic_sword.upgrade_level * 10
            )

            print("\n>> Ren kiem ma thuat thanh cong!")
            print(f"Ten vu khi: {new_magic_sword.name}")
            print(f"Loai: MagicSword")
            print(f"Cap cuong hoa: {new_magic_sword.upgrade_level}")
            print(f"Sat thuong goc: {new_magic_sword.base_damage}")
            print(f"Suc manh phep thuat: {new_magic_sword.magic_power}")
            print(f"Sat thuong tong: {total_dmg}")

            print("\nGiai thich phep tinh:")
            print(
                f"Sat thuong vat ly = {new_magic_sword.base_damage} + {new_magic_sword.upgrade_level} * 10 = {physical_dmg}"
            )
            print(f"Sat thuong phep  = {new_magic_sword.magic_power}")
            print(
                f"Sat thuong tong = {physical_dmg} + {new_magic_sword.magic_power} = {total_dmg}"
            )

        elif choice == "4":
            print("\n--- THAM DINH VU KHI ---")
            if len(inventory) < 2:
                print("Can it nhat 2 vu khi trong kho de tham dinh!")
            else:
                w1 = inventory[0]
                w2 = inventory[1]

                print("Vu khi thu nhat:")
                print(
                    f"{w1.name} | Loai: {w1.__class__.__name__} | Sat thuong: {w1.calculate_total_damage()}\n"
                )
                print("Vu khi thu hai:")
                print(
                    f"{w2.name} | Loai: {w2.__class__.__name__} | Sat thuong: {w2.calculate_total_damage()}\n"
                )

                try:
                    print("Ket qua: ", end="")
                    # Ứng dụng nạp chồng toán tử >
                    if w1 > w2:
                        print(f"{w1.name} manh hon {w2.name}.")
                    elif w2 > w1:
                        print(f"{w2.name} manh hon {w1.name}.")
                    else:
                        print("Hai vu khi co suc manh ngang nhau.")
                except TypeError as e:
                    print(f"Loi tham dinh: {e}")

        elif choice == "5":
            print("\n--- DUNG HOP VU KHI ---")
            if len(inventory) < 2:
                print("Can it nhat 2 vu khi trong kho de dung hop!")
            else:
                w1 = inventory[0]
                w2 = inventory[1]

                print("Dang dung hop 2 vu khi dau tien trong kho...\n")
                print(
                    f"Vu khi 1: {w1.name} | Cap: {w1.upgrade_level} | Sat thuong: {w1.calculate_total_damage()}"
                )
                print(
                    f"Vu khi 2: {w2.name} | Cap: {w2.upgrade_level} | Sat thuong goc (base_damage): {w2.base_damage}\n"
                )

                try:
                    # Ứng dụng nạp chồng toán tử +
                    new_weapon = w1 + w2

                    # Xóa 2 vũ khí cũ
                    inventory.pop(0)
                    inventory.pop(0)

                    # Thêm vũ khí mới
                    inventory.append(new_weapon)

                    print(">> Dung hop vu khi thanh cong!")
                    print(f"Da xoa khoi kho: {w1.name}")
                    print(f"Da xoa khoi kho: {w2.name}\n")

                    print(f"Vu khi moi: {new_weapon.name}")
                    print(f"Loai: {new_weapon.__class__.__name__}")
                    print(f"Cap cuong hoa: {new_weapon.upgrade_level}")
                    print(f"Sat thuong tong: {new_weapon.calculate_total_damage()}")

                    print("\nGiai thich:")
                    print(
                        f"Base damage moi = {w1.base_damage} + {w2.base_damage} = {new_weapon.base_damage}"
                    )
                    print(
                        f"Cap cuong hoa moi = {w1.upgrade_level} + {w2.upgrade_level} = {new_weapon.upgrade_level}"
                    )
                    print(
                        f"Sat thuong tong = {new_weapon.base_damage} + {new_weapon.upgrade_level} * 10 = {new_weapon.calculate_total_damage()}"
                    )
                except TypeError as e:
                    print(f"Loi dung hop: {e}")

        elif choice == "6":
            print("Thoat Lo Ren. Hen gap lai Anh hung!")
            break

        else:
            print("Chuc nang khong ton tai. Vui long chon tu 1 den 6.")


if __name__ == "__main__":
    main()
