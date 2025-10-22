# # # ###############################################################
#                  prakticky priklad od GTP 
# # # ###############################################################
# ________________________________________________________________________
#  # ###############################################################
# TECHNICAL PART:
border_line= "_ _ _ _ _ "
# ________________________________________________________________________
print(border_line*10)
print()
# ________________________________________________________________________

# ________________________________________________________________________
# PRAKTICKY PRIKLAD 
import pickle
import os
import hashlib, getpass
# order mannager :
# PRODUCTS CLASSis___________________________________________________________
class Product:
    def __init__(self, name, price, stock):
        self.name = name 
        self.price = price 
        self.stock = stock

    def __eq__(self, other):
        return self.name == other.name
    
    def __hash__(self):
        return hash(self.name)
    
class Electronic(Product):
    def __init__(self, name, price, stock, warranty):
        super().__init__(name, price, stock)
        self.warranty = warranty 

class Food(Product):
    def __init__(self, name, price, stock, expiration):
        super().__init__(name, price, stock) 
        self.expiration = expiration

class Tools(Product):
    def __init__(self, name, price, stock,warranty):
        super().__init__(name, price, stock)
        self.warranty=warranty

class Order_product:
    def __init__(self, name, price, pcs):
        self.name=name
        self.price=price
        self.pcs=pcs

    def __eq__(self, other):
        return self.name == other.name
    def __hash__(self):
        return hash(self.name)
    def __add__(self, other):
        if self == other:
            return Order_product(self.name, self.price, self.pcs+other.pcs)
# __________________________________________________________________________
# CUSTOMER__________________________________________________________________        
class Customer:
    def __init__(self, login, password):
        self.login=login
        self.password=password
        self.orders=[]
    
    def __eq__(self, other):
        return self.login == other.login
    def __hash__(self):
        return hash(self.login)
# __________________________________________________________________________
# ORDER_____________________________________________________________________

class Order:
    def __init__(self, number, pcs, price):
        self.number=number
        self.pcs=pcs
        self.price=price
        self.list_products=set()

    def total_price_cal(self):
        total_price=0
        for product in self.list_products:
            total_price+=(product.price*product.pcs)
        print(f"______total order# {self.number} price is: {total_price} euro\n")
        return total_price
                
    def order_console(self):
        while True:
            print(f"______ORDER #{self.number} MENU________")
            self.total_price_cal()
            options={
                "1": self.add_product,
                "2": self.show_products,
                "3": self.remove_product,
                "4": self.finish_order,
                "5": self.return_to_main
            }
            choice=market.get_valid_input("1.[add_product],2.[show_product], 3.[remove_product], 4.[finish_order] 5.[return]|", options.keys())
            options[choice]()
            if choice=="5":
                return
            print()
    
    def finish_order(self):
        print(f"\n__________Order #{self.number} have this products:\n")
        self.show_products()
        self.total_price_cal()
        if self.total_price_cal() == 0:
            print(f"this order# {self.number} is empty")
        else:
            choice=market.get_valid_input("finish this order [y/n]: ",["y","n"])
            if choice =="y":
                market.archive_orders.append(self)
                market.logged_customer.orders.remove(self)
                print("_______________________________________________")
                print(f"Order #{self.number} was finished and archived")
                print("_______________________________________________")
                market.save_file()
                market.main_console()
                
            elif choice =="n":
                print("cancellation of order completion")
    
    def add_product(self):
        while True:
            market.show_products()
            if not market.products:
                return
            product_name=input("enter product: ").lower()
            found_product=None
            for product in market.products:
                if product.name == product_name:
                    found_product=product
                    break
            if found_product:
                while True:
                    order_pcs=int(input("enter pcs: "))
                    if order_pcs>found_product.stock: 
                        print(f"on stock is: {found_product.stock}, reenter corretct pcs\n")
                        if found_product.stock==0:
                            print("stock is: 0")
                            break
                        continue
                    else:
                        order_product=Order_product(found_product.name,found_product.price, order_pcs)
                        existing_product=None
                        for product in self.list_products:
                            if product == order_product:
                                existing_product = product
                        if existing_product:
                            self.list_products.remove(existing_product)
                            self.list_products.add(existing_product+order_product)
                        else:
                            self.list_products.add(order_product)
                        found_product.stock-=order_pcs
                        market.save_file()
                        break
                break
            else:
                print("this product not exist")
                continue

    def remove_product(self):
        self.show_products()
        if not self.list_products:
            return
        else:
            name=input("enter name: ")
            pcs=int(input("enter pcs: "))
            found_product=None
            for product in self.list_products:
                if product.name == name:
                    found_product=product
                    break
            if found_product:
                if found_product.pcs>=pcs:
                    for product in market.products:
                        if product == found_product:
                            product.stock+=pcs
                            found_product.pcs-=pcs
                            break
                    if found_product.pcs==0:
                            self.list_products.remove(found_product)
                    market.save_file()
                else:
                    print("not enough stock to remove")
                
    def show_products(self):
        if not self.list_products:
            print("___No product added_____")
        else:
            order=market.logged_customer.orders[-1].number
            login=market.logged_customer.login
            print(f"order# {order} user: {login}\n")
            for product in self.list_products:
                print(f"product {product.name}, with price {product.price}, pcs: {product.pcs}")
            
    def return_to_main(self):
                market.save_file()
                print("returning.....")
# __________________________________________________________________________
# STORE_____________________________________________________________________

class Store:
    def __init__(self, name):
        self.name=name
        self.customers=set()
        self.products=set()
        self.archive_orders=[]
        self.logged_customer=None
        self.order_counter=1
#   TOOLS_________________________________________________________ 

    # DEF EMPTY_________________________________________________
    def empty_customers(self):
        if not self.customers:
            print("_____List of Customers is EMPTY_____\n")
            return None
        else: 
            return True
        
    def empty_products(self):
        if not self.products:
            print("_____List of products is EMPTY_______\n")
            return None
        else:
            return True
        
    # DEF GET VALID______________________________________________   
    def get_valid_input(self, prompt, valid_options):
        while True:
            choice=input(prompt)
            if choice in valid_options:
                return choice
            else:
                print("your option is incorect, reenter....")
                continue

    def get_valid_login(self):
        while True:
            login=input("enter login: ")
            found_customer=None
            for customer in self.customers:
                if customer.login == login:
                    self.logged_customer=customer
                    found_customer = customer
                    self.save_file()
                    break
            if not found_customer:
                print("incorrect login, reenter....")
                continue
            while True:
                password=input("enter password: ")
                if found_customer.password == password:
                    print("login is successfully\n")
                    return found_customer
                else:
                    print("incorrect password, reeter.....")
                    continue  

    def get_valid_product(self):
        while True:
            name=input("enter product name: ")
            found_product=None
            for product in self.products:
                if product.name == name:
                    found_product=product
                    return found_product
            if not found_product:
                print("this product not created.....")
                continue

    # MAIN CONSOLE______________________________________________   
    def main_console(self):
        while True:
            print(f"________STORE MANAGER: {self.name}\n")
            self.load_file()
            print("________OPTION MENU: \n")
            options={
                "1": self.login,
                "2": self.registration,
                "3": self.show_customers,
                "4": self.delete_customer,
                "5": self.products_menu,
                "6": self.show_archive_orders,
                "7": self.quit
            }
            choice=self.get_valid_input("1.[login], 2.[registration],3.[show_customers],4.[delete_customer], 5.[products], 6.[archive_orders], 7.[quit_manager]\n:: ",options.keys())
            print()
            options[choice]()
    # MAIN MENU____________________________________________________ 
    def login(self):
        if self.empty_customers() is None:
            return
        self.get_valid_login()
        if not self.logged_customer.orders:
            order=Order(self.order_counter,0,0)
            self.order_counter+=1
            print(f"creating order # {order.number}\n")
            self.logged_customer.orders.append(order)
            order.order_console()
        else:
            last_order=self.logged_customer.orders[-1]
            print(f"entering to order #{last_order.number}\n")
            self.save_file()
            last_order.order_console()
        
    def registration(self):
        login=input("enter login\n: ")
        password=input("enter password \n: ")
        customer=Customer(login,password)
        self.customers.add(customer)
        self.save_file()

    def show_customers(self):
        if self.empty_customers() is None:
            return
        print("CUSTOMERS: ")
        for customer in self.customers:
            print(f"{customer.login},{'*'*len(customer.password)}")
    
    def delete_customer(self):
        if self.empty_customers() is None:
            return
        self.show_customers()
        while True:
            found_customer=self.get_valid_login()
            if not found_customer:
                print("acount not found")
                continue
            else:
                confirm =self.get_valid_input("are you sure you want to delete this account? (y/n)",["y", "n"])
                if confirm == "y":
                    print(f"account {found_customer.login} has been deleted!\n")
                    self.customers.remove(found_customer)
                    self.save_file()
                    return
                else:
                    print("Account deleting canceled!\n")
                    return

    def show_archive_orders(self):
        if self.archive_orders==[]:
            print("archive orders is empty")
            return
        else:
            print("archive_orders: \n")
            for order in self.archive_orders:
                print(f"archived order#: {order.number}: \n")
                for product in order.list_products:
                    print(f"product {product.name}, with price {product.price}, pcs: {product.pcs}")
                print()
         
    # PRODUCT MENU_____________________________________________________       
    def products_menu(self):

        while True:
            print("_____products MENU______")
            options={
                "1": self.add_product,
                "2": self.add_stock,
                "3": self.remove_product,
                "4": self.show_products,
                "5": self.return_to_main
            }
            choice=self.get_valid_input("1.[add_product], 2.[add_stock], 3.[remove_product], 4.[show_products], 5.[return], \n:: ",options.keys())
            print()
            if choice=="5":
                options[choice]()
                self.save_file()
                return
            else:
                options[choice]()

    def add_product(self):
        product_type=self.get_valid_input("1.[Electronic], 2.[Food], 3.[Tools]",["1","2","3"])
        name=input("product_name: ").lower()
        try:
            price=float(input("price: "))
            stock=int(input("stock: "))
        except ValueError:
            print("inccorect input...")
            return
        if product_type =="1":
            warranty=int(input("warranty: "))
            product=Electronic(name,price,stock,warranty)
        elif product_type =="2":
            expiration=input("expiration: ")
            product=Food(name,price,stock,expiration)
        elif product_type =="3":
            warranty=int(input("warranty: "))
            product=Tools(name,price,stock,warranty)
        self.products.add(product)
        print(f"{product.name} added succesfully!\n")
        self.save_file()
    
    def add_stock(self):
        self.show_products()
        if not self.products:
            return
        name=input("enter product for raise: ")
        pcs=int(input("enter pcs for raise: "))
        found_product=None
        for product in self.products:
            if product.name == name:
                found_product=product
                break
        if found_product:
            found_product.stock+=pcs
            print(f"produc: '{found_product.name}' is raised")
            market.save_file()
        else:
            print("product not found")
            return

    def remove_product(self):
        while True:
            if self.empty_products() is None:
                return
            self.show_products()
            found_product=self.get_valid_product()
            if not found_product:
                print("reenter product please....")
                continue
            else:
                confirm=self.get_valid_input("you are sure for deleting product[y/n]: ", ["y", "n"])
                if confirm == "y":
                    print(f"product: {found_product.name} has been deleted\n")
                    self.products.remove(found_product)
                    self.save_file()
                    return
                else:
                    print("product deleting is canceled")
                    return

    def show_products(self):
        if self.empty_products() is None:
            return
        for product in self.products:
            print(f"{product.name}, price: {product.price} euro, stock: {product.stock} pcs")
        print()

    def return_to_main(self):
        return print("returning to MAIN MENU.......")
        
    # CONSOLE CONTROLE_____________________________________________________

    def save_file(self):
        with open("file_customers.pkl","wb") as file:
            pickle.dump(self.customers, file)
        with open("file_products.pkl","wb") as file:
            pickle.dump(self.products, file)
        with open("file_log_cus.pkl", "wb") as file:
            pickle.dump(self.logged_customer, file)
        with open("file_archive_orders.pkl", "wb") as file:
            pickle.dump(self.archive_orders, file)

        with open("file_order_counter.pkl", "wb") as file:
            pickle.dump(self.order_counter, file)
      
    def load_file(self):
        if os.path.exists("file_customers.pkl"):
            with open("file_customers.pkl", "rb")as file:
                self.customers=pickle.load(file)
        else:
            print("No file found, starting with an empty list.")
        
        if os.path.exists("file_products.pkl"):
            with open("file_products.pkl", "rb")as file:
                self.products=pickle.load(file)
        else:
            print("No file found, starting with an empty list.")

        if os.path.exists("file_log_cus.pkl"):
            with open("file_log_cus.pkl", "rb")as file:
                self.logged_customer=pickle.load(file)
        else:
            print("No file found, starting with an empty list.")
        
        if os.path.exists("file_archive_orders.pkl") and os.path.getsize("file_archive_orders.pkl") > 0:
            with open("file_archive_orders.pkl", "rb") as file:
                self.archive_orders = pickle.load(file)
        else:
            self.archive_orders=[]

        if os.path.exists("file_order_counter.pkl"):
            with open("file_order_counter.pkl", "rb") as file:
                self.order_counter = pickle.load(file)
        else:
            self.order_counter=1
        
    def quit(self):
        self.save_file()
        print("Existing the manager......")
        exit()

market=Store("Store")
market.main_console()
