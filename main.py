import json
import os
import subprocess
import time
from rich.console import Console
import requests
from rich.table import Table
from rich import box
from pystyle import Colors, Colorate
from pystyle import Write, Colors

console=Console()

# cls works on windows, clear works on linux and mac
if os.name == "nt":
    clear_cmd="cls"
else:
    clear_cmd="clear"

try:
    with open('database.json', "r") as File:
        data=File.read()
        data=json.loads(data)
except (FileNotFoundError, json.JSONDecodeError):
    print("database.json is missing or broken, starting with an empty database")
    time.sleep(2)
    data={"data_values":{"SoldCount":0,"Products_Sold_Value":0,"TotalRevenue":0},"categories_details":{}}

    
def logo(d):
    
    Write.Print("""
                             
                              ██████╗ ██╗   ██╗ █████╗ ███╗   ██╗████████╗██╗██╗  ██╗
                             ██╔═══██╗██║   ██║██╔══██╗████╗  ██║╚══██╔══╝██║╚██╗██╔╝
                             ██║   ██║██║   ██║███████║██╔██╗ ██║   ██║   ██║ ╚███╔╝ 
                             ██║▄▄ ██║██║   ██║██╔══██║██║╚██╗██║   ██║   ██║ ██╔██╗ 
                             ╚██████╔╝╚██████╔╝██║  ██║██║ ╚████║   ██║   ██║██╔╝ ██╗
                              ╚══▀▀═╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝   ╚═╝╚═╝  ╚═╝
                                                                                  
                             PRODUCT MANAGEMENT SYSTEM

""",Colors.blue_to_green, interval=d)

#set values


SoldCount=data['data_values']['SoldCount']
Products_Sold_Value=data['data_values']['Products_Sold_Value']
TotalRevenue=data['data_values']['TotalRevenue']


#Telegram
def Telegram_Bot_Send_Message(message):
    Mode=data["Tele_Conf"]["Mode"]
    if Mode == "ON" and data["Tele_Conf"]["Token"] != "" and data["Tele_Conf"]["ChatId"]!="":
        ChatId=data["Tele_Conf"]["ChatId"]
        Token=data["Tele_Conf"]["Token"]
        url = f"https://api.telegram.org/bot{Token}/sendMessage?chat_id={ChatId}&text={message}"
        requests.get(url)
    else:
        return "OFF"


def Save_Data_File():
    with open('database.json', 'w') as File:
        json_data=json.dumps(data)
        File.write(json_data)


TotalStock=None
TotalStockValue=None
def Calculate_Total_Stock():
    total=0
    for category_name in data['categories_details']:
        for product_name in data['categories_details'][category_name]['products']:
            total+=int(data['categories_details'][category_name]['products'][product_name]['stock'])
    return total


def Calculate_Total_Stock_Value():
    total=0
    for category_name in data['categories_details']:
        for product_name in data['categories_details'][category_name]['products']:
            stock=int(data['categories_details'][category_name]['products'][product_name]['stock'])
            price=float(data['categories_details'][category_name]['products'][product_name]['price'])
            total+=price*stock
    return round(total,2)


def Calculate_Products_Count():
    total=0
    for category_name in data['categories_details']:
        total+=len(data['categories_details'][category_name]['products'])
    return total


def Calculate_Revenue(category_name, product_name, quantity):
    revenue=float(data['categories_details'][category_name]['products'][product_name]['revenue'])
    return round(revenue*quantity,2)


def Calculate_Products_Sold_Value(category_name, product_name, quantity):
    price=float(data['categories_details'][category_name]['products'][product_name]['price'])
    return round(price*quantity,2)


def Update_Sale_Data(quantity, revenue, products_value):
    global SoldCount, TotalRevenue, Products_Sold_Value
    SoldCount+=quantity
    TotalRevenue=round(TotalRevenue+revenue,2)
    Products_Sold_Value=round(Products_Sold_Value+products_value,2)
    data['data_values']['SoldCount']=SoldCount
    data['data_values']['TotalRevenue']=TotalRevenue
    data['data_values']['Products_Sold_Value']=Products_Sold_Value


def Save_Order_History(product_name, quantity, products_value, revenue):
    with open("order_history.txt", "a") as File:
        File.write(f"Product name: {product_name}\n")
        File.write(f"Sold quantity: {quantity}\n")
        File.write(f"Sold value: {products_value}$\n")
        File.write(f"Revenue: {revenue}$\n")
        File.write(f"Time: {time.strftime('%d-%m-%Y %H:%M')}\n")
        File.write("--------------------\n\n")



def Get_All_Values():
    global TotalStock,TotalStockValue
    TotalStock=Calculate_Total_Stock()
    TotalStockValue=Calculate_Total_Stock_Value()


def product(category_name):
    global data,SoldCount,TotalRevenue,Products_Sold_Value

    while True:
        subprocess.run(clear_cmd, shell=True)
        print(Colorate.Horizontal(Colors.yellow_to_red,"""
        ─══════════════════════════☆☆══════════════════════════─
                    Welcome To Products Section
        ─══════════════════════════☆☆══════════════════════════─
        """))
        products_list=list(data['categories_details'][category_name]['products'].keys())

        table=Table(box=box.ASCII2,style='purple4')
        table.add_column('Id',justify='center',style='bright_yellow')
        table.add_column('Products',justify='center',style='bright_green')
        if products_list != []:
            for i in range(len(products_list)):
                stock=data['categories_details'][category_name]['products'][products_list[i]]['stock']
                price=data['categories_details'][category_name]['products'][products_list[i]]['price']
                revenue=data['categories_details'][category_name]['products'][products_list[i]]['revenue']
                details=data['categories_details'][category_name]['products'][products_list[i]]['details']
                table.add_row(str(i),str(products_list[i]).ljust(20)+f" | stock={stock}, price= {price}$, revenue={revenue}$, details={str(details)}")


            console.print(table)


            print('\n[a] Add Product')
            print('[r] Remove product')
            print('[s] Sell product')
            print('[b] back')
        else:
            print('\n[a] Add Product')
            print('[b] back')


        choice=input("\nEnter Your Choice[\033[32m>>\033[0m]:  ")

        if choice == 'a':
            Product_name=input('Enter product name: ').strip()
            if Product_name == "":
                console.print("Product name cannot be empty",style="red")
                time.sleep(2)
                continue
            exists=False
            for i in range(len(products_list)):
                if products_list[i].lower() == Product_name.lower():
                    exists=True
            if exists:
                console.print("This product already exists",style="red")
                time.sleep(2)
                continue
            Product_price=input('Enter product price: ')
            Product_stock=input('Enter product stock: ')
            Product_revenue=input('Enter product revenue: ')
            Product_details=input('Enter product details: ')

            try:
                Product_price=float(Product_price)
                Product_stock=int(Product_stock)
                Product_revenue=float(Product_revenue)
            except ValueError:
                console.print("Invalid price, stock, or revenue",style="red")
                time.sleep(2)
                continue

            if Product_price < 0 or Product_stock < 0 or Product_revenue < 0:
                console.print("Values cannot be negative",style="red")
                time.sleep(2)
                continue

            data['categories_details'][category_name]['products'][Product_name]={"price":Product_price,"stock":Product_stock,"revenue":Product_revenue,"details":Product_details}
            Save_Data_File()
            console.print('Product added successfully',style="green")
            time.sleep(2)

        elif choice == 'r':
            if products_list == []:
                console.print("No products to delete",style="yellow")
                time.sleep(2)
                continue
            choice=input("Product number to delete: ")
            if choice.isdecimal() and 0 <= int(choice) < len(products_list):
                sure=input("Are you sure you want to delete this product? (y/n): ")
                if sure != "y":
                    continue
                data['categories_details'][category_name]['products'].pop(products_list[int(choice)])

                Save_Data_File()
                console.print("Product deleted successfully",style="green")
                time.sleep(2)
            else:
                console.print("You entered wrong choice",style="red")
                time.sleep(2)

        elif choice == "s":
            if products_list == []:
                console.print("No products to sell",style="yellow")
                time.sleep(2)
                continue
            choice=input("Enter product Id: ")
            if not choice.isdecimal() or not (0 <= int(choice) < len(products_list)):
                console.print("you entered wrong choice",style="red")
                time.sleep(2)
                continue
            Product_name=products_list[int(choice)]
            sell_quantity=input("Enter quantity to sell: ")
            if not sell_quantity.isdecimal() or int(sell_quantity) <= 0:
                console.print("Invalid quantity",style="red")
                time.sleep(2)
                continue
            sell_quantity=int(sell_quantity)
            current_stock=int(data['categories_details'][category_name]['products'][Product_name]['stock'])
            if sell_quantity > current_stock:
                console.print("Not enough stock",style="yellow")
                time.sleep(2)
                continue

            new_stock=current_stock-sell_quantity
            data['categories_details'][category_name]['products'][Product_name]['stock']=new_stock

            revenue=Calculate_Revenue(category_name,Product_name,sell_quantity)
            products_value=Calculate_Products_Sold_Value(category_name,Product_name,sell_quantity)
            Update_Sale_Data(sell_quantity,revenue,products_value)
            Save_Order_History(Product_name,sell_quantity,products_value,revenue)
            message = f"Product name: {Product_name}\nSold quantity: {sell_quantity}\nSold value: {products_value}$\nRevenue: {revenue}$\nTime: {time.strftime('%d-%m-%Y %H:%M')}"
            Telegram_Bot_Send_Message(message)
            Save_Data_File()
            console.print("Product sold successfully",style="green")
            time.sleep(2)
        elif choice == 'b':
            break
        else:
            console.print("You entered wrong choice",style="red")
            time.sleep(2)


def category():
    global data
    while True:
        subprocess.run(clear_cmd, shell=True)
        print(Colorate.Horizontal(Colors.yellow_to_red,"""
    ─══════════════════════════☆☆══════════════════════════─
                Welcome To Category Section
    ─══════════════════════════☆☆══════════════════════════─
        """))
        categories_list= list(data["categories_details"].keys())

        table=Table(box=box.ASCII2,style='cyan',caption="you can enter Id number to add products")
        table.add_column('Id',justify='center',style='bright_yellow')
        table.add_column('Categories',justify='center',style='bright_green')


        for i in range(0, len(categories_list)):    
            table.add_row(str(i),categories_list[i])

        console=Console()
        console.print(table)

        print('\n[a] Add Category')
        print('[r] Remove Category')
        print('[b] Back')

        choice=input("\nEnter Your Choice[\033[32m>>\033[0m]:  ")


        #add category
        if choice == 'a':
            category_name=input("Enter your category name: ").strip()
            if category_name == "":
                console.print("Category name cannot be empty",style="red")
                time.sleep(2)
                continue
            exists=False
            for i in range(len(categories_list)):
                if categories_list[i].lower() == category_name.lower():
                    exists=True
            if exists:
                console.print("This category already exists",style="red")
                time.sleep(2)
                continue

            data['categories_details'][category_name]={"products":{}}
            Save_Data_File()
            console.print("Category added successfully",style="green")
            time.sleep(2)
            
            
        
        elif choice == 'r':
            choice=input('Category number to delete: ')
            if choice.isdecimal() and (0 <= int(choice) < len(categories_list)):
                sure=input("Are you sure you want to delete this category and all its products? (y/n): ")
                if sure != "y":
                    continue
                data['categories_details'].pop(categories_list[int(choice)])
                Save_Data_File()
                console.print('Category deleted successfully',style="green")
                time.sleep(2)
            else:
                console.print('you entered wrong choice',style="red")
                time.sleep(2)


        elif choice == 'b':
            break

    
        elif choice.isdecimal() == True:
            if int(choice) < len(categories_list):
                product(categories_list[int(choice)])
            else:
                console.print("You entered wrong choice",style="red")
                time.sleep(2)

            

        else:
            console.print("You entered wrong choice",style="red")
            time.sleep(2)


def dashboard():
    subprocess.run(clear_cmd, shell=True)
    Get_All_Values()


    Products_Count=Calculate_Products_Count()

    categories_count=len(data["categories_details"].keys())

    table=Table(box=box.ROUNDED,style='bright_magenta')
    table.add_column('Total Stock',justify='center',style='gold1')
    table.add_column('Total Stock Value',justify='center',style='green bold')
    table.add_column('Products Count',justify='center',style='dodger_blue1')
    table.add_column('Categories Count',justify='center',style='dodger_blue1')
    table.add_column('Sold Count',justify='center',style='dodger_blue1')
    table.add_column('Products Sold Value',justify='center',style='dodger_blue1')
    table.add_column('Total Revenue',justify='center',style='bright_green bold blink')

    table.add_row(
                  str(TotalStock),
                  str(TotalStockValue) + "$",
                  str(Products_Count),
                  str(categories_count),
                  str(data['data_values']['SoldCount']),
                  str(data['data_values']['Products_Sold_Value']) +"$",
                  str(data['data_values']['TotalRevenue']) + "$"
                  
                  )
    console = Console()
    console.print(table)

    input("Enter Any Key To Return Menu...")


def Reset():
    global data, SoldCount, Products_Sold_Value, TotalRevenue
    subprocess.run(clear_cmd, shell=True)
    print("1. Reset all database")
    print("2. Reset sell data (SoldCount,Products_Sold_Value,TotalRevenue)")
    print("[b] Back")
    choice=input("\nEnter your choice: ")
    if choice == "1":
        sure=input("This will delete everything. Are you sure? (y/n): ")
        if sure != "y":
            return
        with open("database.json", "w") as File:
            File.write('{"data_values":{"SoldCount":0,"Products_Sold_Value":0,"TotalRevenue":0},"categories_details":{}}')

        with open('database.json', "r") as File:
            data=File.read()
            data=json.loads(data)

        SoldCount=0
        Products_Sold_Value=0
        TotalRevenue=0
        console.print("Database reset successfully",style="green")
        time.sleep(2)

    elif choice == "2":
        sure=input("Reset the sell data? (y/n): ")
        if sure != "y":
            return
        data['data_values']['SoldCount']=0
        data['data_values']['Products_Sold_Value']=0
        data['data_values']['TotalRevenue']=0
        SoldCount=0
        Products_Sold_Value=0
        TotalRevenue=0
        Save_Data_File()
        console.print("Sell data reset successfully",style="green")
        time.sleep(2)
    elif choice == "b":
        pass
    else:
        print("wrong choice")
        time.sleep(2)


def main():
    logo(0.006)
    while True:
        # time.sleep(1.5)
        subprocess.run(clear_cmd, shell=True)
        logo(0)
        print("1. Dashboard")
        print("2. Inventory Manage")
        print("r. Reset")
        print("e. Exit")

        choice=input("Enter Your Choice[\033[32m>>\033[0m]:  ")
        # time.sleep(1.5)
        if choice == "1":
            dashboard()

        elif choice == "2":
            category()

        elif choice == "r":
            Reset()

        elif choice == "e":
            break
        else:
            console.print("You Entered Wrong Number.",style="red")
            time.sleep(1.5)










try:
    main()
except (KeyboardInterrupt, EOFError):
    pass
print("Goodbye!")
