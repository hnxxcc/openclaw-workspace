from high_speed_data_source import HighSpeedDataSource
ds = HighSpeedDataSource()
p = ds.get_tencent_price_fast('000988')
print(f"华工科技：{p['price']:.2f}元 ({p['change_pct']:+.2f}%)")
